# Xiaomi 18 Pro Max \(JohnsonGee\)

[JohnsonGee/UniXNU-madrid](https://github.com/JohnsonGee/UniXNU-madrid)

<div v-pre>

Xiaomi 18 Pro Max targeting iOS 27.0.1 of the iPhone 17. The native arm64e DEVELOPMENT kernel links with the board services. UEFI handed control to a standalone ARM64 test program in QEMU. The prelinked XNU starts on a virtual board in QEMU and matches MdrPeripherals. There it authenticates the system volume of iOS 27.0.1, and the original launchd goes through its boot tasks with a data volume on a virtual disk. Nothing has run on a phone.

Source record: [porting.toml](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/porting.toml), `10be10a214e332ecc8c0cfcee117e7c71009325c`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `host-verified` |
| [Display](#display) | `host-verified` |
| [Input](#input) | `host-verified` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `host-verified` |
| [baseband](#baseband) | `planned` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `host-verified` |
| [charging](#charging) | `host-verified` |
| [usb](#usb) | `host-verified` |
| [camera](#camera) | `host-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`host-verified`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU 1fdfbc52d9d3aa72e29ac7ff686a02887d22c1eb, the SoC kits at the commit in feeds.toml, clang and LLVM 19 or later, dtc and Python 3.11.

### Configuration {#configuration-configuration}

- board.toml selects SM8975, pages of 16 KiB and the profile in os-profiles/ios-27.0.1-24A446-v57ap. configs/madrid\_defconfig leaves the UFS and GPU drivers of other boards off. tools/setup.py checks out the pinned sources.

### Procedure {#configuration-procedure}

- Run python3 tools/setup.py, then python3 tools/check.py. Run ./unixnu status -D ../UniXNU-madrid in the UniXNU checkout to see the resolved layers.
- On macOS with Xcode 26.6, run python3 tools/link\_kernel.py in the device checkout. See docs/testing.md.
- On Linux, build the toolchain with python3 tools/linux\_toolchain.py PREFIX, set UNIXNU\_TOOLCHAIN to PREFIX and run the same commands. See docs/linux-kernel.md. This is for finding faults. The kernel of the macOS job is the one that counts.

### Development findings {#configuration-findings}

- tools/progress.py counts the percentages of both READMEs from docs/roadmap.md, and tests/test\_roadmap.py fails if they differ. Half of a feature is its tasks on a computer and half those on a phone, so nothing that no phone has run is above 50%. A new task has to be listed there under a feature, as D7.1 and D7 are for the identity as iPhone 18 Pro Max, D8.1 and D8 for the Dynamic Island, N4.1, N4 and N5 for NFC, D9.1 and D9 for the always-on display, P4.1 and P4 for the charge limit, and P5.1 and P5 for wireless charging.
- iokit/Gpu.cpp and iokit/MdrAccelerator.cpp are objects of the kernel. tools/gpu\_bindings.py replaces the calls of the superclass, and K3 also compares that class with the release.
- The pin of the SoC kits moved to 2ae715a for the loader of the Wi-Fi firmware. That commit also has the first interrupts of the pins, the signals and the PCIe port, which no board code uses yet. All checks pass with it.
- The issue form asks for the yes of the owner to each step on a phone, not for a spare phone.
- tools/check.py looks for a header beside the file that includes it as well, as compilers do.
- .github/workflows/iokit.yml compares the table of the display class with the linked kernel in K3, beside the one of the digitizer.
- The prelinked kernel has IOMobileGraphicsFamily and IOSurface as roots, without IOAVFamily and AppleM2ScalerCSCDriver. The matcher left 89 addresses without a counterpart. The reviewed pairs fill them: classes register a name, so their vtables are found in both kernels, and equal slots with equal signature numbers are the same function. One function has no public source. patches/xnu/platform-function-without-dext.patch answers in its place that there is no such driver.
- patches/xnu/ram-log.patch hooks gc\_enable\(\) of the console of XNU, which is where that console starts to show text. Until then the patch draws the log itself. It also ends the measurement of disabled preemption and interrupts after each line, as the kernel does for its own slow output.
- A macOS run takes about 40 minutes, and on 2027-01-02 pushes to main came faster, so ten runs in a row gave no result for K2 to K5: nine jobs on Intel were cancelled and one lost a download. In .github/workflows/iokit.yml a run on main now finishes and the newest push waits for it. Other branches still replace the run before.
- The SoC kits are pinned at 3bc6d9c, which has the device driver of the USB controller, can turn off the GX domain of the GPU and has ArtSensor with the errors of a sensor and sensors without a default, the frame duration of the vendor, and files for programs of the ADSP with one folder in memory that they can change. Before 9f6a11d, ArtAudio and ArtPower had a type with the same name, so the service of the ADSP could not include both. Each kit had passed its own tests. The SoC repository now compiles the headers of all kits together.
- package/install runs under Android and is in neither archive nor in the kernel. tools/check.py lets it include package/links only, for the code that reads partition tables, checks maps of files and writes through them. package/install/module is a module for the kernel of Android and uses nothing of it.
- The IOKit objects workflow first lets fsck\_apfs and macOS look at volumes of tools/apfs.py, since XNU in QEMU is the only other reader. Then it cuts the power of the virtual board with system volumes that have nothing of Apple, so it needs no image of an IPSW.
- The last step of the IOKit objects workflow stops copies of the prelinked kernel on purpose with tools/stop\_test.py \(L0\). It comes last, so that a stop that is not found does not hide the results of the storage.
- With CONFIG\_XNU\_OWNER\_DATA\_MOUNT XNU waits for the data volume of the defconfig after its root and panics without it. tools/kernel\_boot.py therefore takes --roots and --data only together.
- The portable code builds into two archives. The runtime of the vendor's charging modules needs -fno-ptrauth-calls because Linux code does not sign function pointers, so it cannot share the flags of the board code.
- The V57AP profile pins the public IOHIDFamily 2238.120.5 headers and the libplatform, libdispatch, libpthread and AvailabilityVersions sources paired with XNU 12377.121.6.
- On macOS 26 Intel, brew install cmake tried to rebuild an already installed tool from source. Check for each build tool before installing it.
- Homebrew has no QEMU, mtools, glib and LLVM 19 for Macs with Intel. The IOKit objects workflow builds the first two with tools/boot\_tools.py and takes LLVM from its release, on both kinds of machine. Its cache has this one folder, saved before the kernel is built and before a file of Apple is fetched. tests/test\_boot\_tools.py compares the programs in it with those that the steps start, and a skipped test names the program that is missing.
- Clang can split -D and XNU\_ARM64\_16K\_PAGES=1 in a compile record. The host test replays a record generated by clang -MJ. tools/iokit.py checks the deployment target, the six imports from Peripherals.cpp and their definitions, and the late class and thunk symbols.
- Native-only staging in UniXNU still needs kernel.prelink.kernel. tools/link\_kernel.py requests --skip-prelink and checks the linker map, the staged Mach-O and the symbols separately.
- Prelinking replaces the native-only kernel/kernel.macho of K2 in the same work directory, so K3 has to run first or keep a copy. docs/prelink-check.md has the evidence for each field of kernel.prelink.
- UniXNU seals the corecrypto text and rewrites the static\_if sites in mach.development.bcm2837.unstripped only. With XNU\_CRYPTO\_BOOTSTRAP=source the prelink has to start from that file, not from the .noctf file of the iPad profiles.
- AppleMobileFileIntegrity reads the room on a kernel stack from the low bits of sp. With pages of 16 KiB a stack of XNU is 16 KiB and aligned to its size, so unixnu\_kernel\_stack\_shift is 14. Kernels with pages of 4 KiB use 15 because their stacks start 8 KiB into an allocation of 32 KiB. patches/xnu/kernel-stack-shift.patch takes the value from stack\_init\(\).
- AppleMobileFileIntegrity panics without the 4 bytes of /chosen/amfi-only-platform-code, so the OS profile sets it. AppleImage4 panics if /chosen/crypto-hash-method is not sha1 or sha2-384, and the profile has the latter. vmm-present is for the virtual board only.
- Upstream clang cannot compile XNU 12377 for arm64e: bsd/sys/ucred.h and osfmk/ipc/ipc\_port.h give \_\_ptrauth a fourth argument, authenticates-null-values. tools/linux/clang-ptrauth-null-values.patch adds it. Apple clang also turns on the discrimination of function pointers by type, which upstream does not. The V57AP components call through 8277 typed and 14 untyped pointers, so the kernel has to use it.
- The port of iig that UniXNU uses on Linux copied the bits of member function pointers in the kernel. With pointer authentication these have another discriminator than the plain function pointers that the generated code calls. tools/linux/iig-member-handlers.patch uses OSMemberFunctionCast.
- The matcher of UniXNU can pair a wrong function silently. On Linux it gave the vtable of IOService and IOService::start to IORootParent, and PAGE\_SHIFT\_CONST to a variable of the console driver. scripts/prelink\_pairs.json has 143 reviewed pairs. Seven correct the matcher and name its mistake, and scripts/prelink\_pairs.py stops at any other contradiction. As fixtures of the kit the same pairs made the matcher lose others.
- XNU 12377 lacks eight functions of Darwin 26 that the components of V57AP call. The OS profile selects darwin26-kpi.patch of UniXNU for them, which also gives amfi\_t the layout that AppleMobileFileIntegrity registers. darwin26-launch-constraint-kpi.patch is not needed yet: AppleMobileFileIntegrity imports only the getter of the launch type.
- Image4 calls two of its four functions of TXM without asking for a monitor: one in Image4::start for each nonce, one in a method of its user client. Neither runs in this prelink, because Image4 is no root and loses its matching rules. The other two follow a check of code\_signing\_configuration.
- AppleMobileFileIntegrity has three pointers into ApplePMGR, all for one function that vmm-present skips. Without ApplePMGR four more components leave the closure. The emitter keeps such pointers without a word, so tools/prelink\_check.py compares them with a reviewed list. A phone would reach that function and needs another way, perhaps the service AppleSoCMisc that it asks for if /arm-io/soc-misc exists.
- A DEVELOPMENT kernel reads /chosen/kernel-ctrr-to-be-enabled, which iBoot writes, and dtrace stops its start with an assertion without it. board.toml sets 0 for the phone and for the virtual board: the SM8975 has no lock of the kernel text for XNU. Three records of other phones in UniXNU have the same assertion and the same value.
- An arm64e file names the ABI of its signed pointers in the CPU subtype. V57AP has 0xc0000002, the ABI of the kernel, and DarwinBoot refuses a fileset in which com.apple.kernel has another value. Upstream clang always writes 0x80000002, the one of programs. tools/linux/llvm-kernel-abi.patch adds a flag for it, and K2 refuses a kernel with another subtype on both machines.
- APFS and IOStorageFamily need 50 more reviewed pairs with the kernel from Linux, for 53 references. Two automatic pairs were wrong: \_proc\_allow\_low\_space\_writes and \_fifo\_inactive had the addresses of neighbours with almost the same code. The import tables of a component are sorted by symbol name, which found the first one: every other name in both components is in order.
- launchd needs three more components of V57AP. Its file is compressed with decmpfs type 4, so exec returns ENOTSUP without AppleFSCompressionTypeZlib. It asks the sandbox for its container before anything else. And exec uses the service of AppleMobileFileIntegrity, which does not start if that is only a dependency, because the emitter takes the matching rules away. So all three are roots. The sandbox registers the policy of AppleMobileFileIntegrity itself, and early\_security\_init is not set any more.
- The sandbox needs four more reviewed pairs, and its sorted import table showed two more wrong automatic ones: \_proc\_is\_rsr had the address of \_csops and \_vnode\_is\_rsr that of a sysctl handler.
- tests/test\_phone\_image.py needs mformat and mcopy of mtools and is skipped without them, so the Check workflow installs mtools.
- A program that asks the kernel for a sysctl that does not exist can abort without a word in the log. launchd did so after its boot tasks: os\_lockdown\_mode\_enabled\(\) of libsystem\_darwin needs security.mac.lockdown\_mode\_state\_public, which the kernel of iOS 27.0.1 has and the public source of XNU has not. tools/sysctls.py lists all that are missing.
- libsystem\_kernel of iOS 27.0.1 passes attributes to posix\_spawn that are 8 bytes longer than in XNU 12377.121.6. patches/xnu/spawn-attributes-of-ios-27.patch changes the struct of the kernel. Look at such structs first when a kernel limit or a flag of a new process makes no sense.
- libmdr.a also holds package/display, which may include package/board only, and package/gpu, which may include package/power too.
- AdrenoHfi.c of AdrenoFirmware is compiled into libmdr.a by tools/build.py. It builds for ARM only, so on other computers the tests compile it through tests/adreno\_hfi.c, which replaces its barriers.
- The SoC kits are pinned at 9630899 for ArtDisplay. The board code does not call that kit yet, so tools/build.py leaves it out of libmdr.a.
- patches/xnu/restart-personality.patch starts MdrRestart together with BSD. The kernel is linked with MdrRecord.o and MdrRestart.o as well. tools/iokit.py knows which object has a class of IOKit and which has only functions.
- The IOKit objects workflow starts XNU from a file of Android with tools/switch\_test.py after the data test \(I1.8\). It needs the firmware of the phone, which tools/firmware.py builds together with the one for QEMU.

### Completion criteria {#configuration-completion}

- tools/check.py passes on a clean checkout, and ./unixnu status resolves every layer and component.

### Current limits {#configuration-limits}

- The native kernel has no prelinked extensions from the V57AP kernelcache. The prelink of the kernel from macOS lacked 15 pairs, before there were reviewed ones. With them, without ApplePMGR, with darwin26-kpi.patch of UniXNU and with image4-without-monitor.patch, a local run on Linux lacks none. The first run on macOS with these inputs stopped at one wrong row of the table. With the corrected row it passed. The pairs depend on the compiler. The limit of the loaded span is that of the virtual board in QEMU, and there is none for the phone. The prelinked kernel has started in QEMU only.

### Next action {#configuration-next_action}

- Repeat K2 to K5 on macOS after every change of the kernel, the pairs or the components.

### Evidence {#configuration-evidence}

- `host`: [The SoC kits are pinned at d3fcdf8, where a pin that could not be confirmed off wakes its user. Local run on Linux with clang 19 without a linked log: 768 tests, 62 of them skipped without private inputs or other programs. One failed because of the machine: QEMU 8.2.2 has another clock for the CPU max than the test expects.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/build.py)
  Command: <code>python3 tools/check.py</code>. Revision: `06f8c2bb4d34fddea63f421566dcbb60328a4940`.
- `host`: [The SoC kits are pinned at e94c582 and ArmCpu at 84026df in a checkout of its own, which the build takes instead of the older copy in UniXNU. ArtCore/Line is part of the board archive, and the link needs MdrInterrupts.o. Local run on Linux with clang 19 without a linked log: 723 tests, 60 of them skipped without private inputs or other programs. Two failed because of the machine: mkbootimg of Ubuntu lacked the module that the workflow adds, and that test passed with it. QEMU 8.2.2 has another clock for the CPU max than the test expects.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/build.py)
  Command: <code>python3 tools/check.py</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `host`: [Local run on Linux without a linked log: all 14 objects of package/iokit compile for the kernel and pass the audit of their symbols, with MdrGpu.o and MdrAccelerator.o. The kernel was not linked with these two yet, but one linked before has every symbol that they need. All 748 tests ran, 65 of them skipped without private inputs or other programs, and none failed.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/iokit.py)
  Command: <code>python3 tools/iokit.py &amp;&amp; python3 tools/check.py</code>. Revision: `609a801e0761d0f8e2d1a67140f47877ffdc50b7`.
- `host`: [The SoC kits are pinned at 4b07dd4. gpu/GpuMemory, gpu/GpuService, ArtGpu and AdrenoHfi.c are part of the board archive and compile for the kernel. Local run on Linux without a linked log: 703 tests, 64 of them skipped without private inputs or other programs. The one failure was mkbootimg of Ubuntu without the module that the workflow adds, and that test passed with it.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/build.py)
  Command: <code>python3 tools/check.py</code>. Revision: `40df95436d8766a62e4c088a9aa08d312ccacda2`.
- `host`: [Local run on Linux without a linked log, after the merge with the start from a file of Android. K2, K3, K4 and K5 passed, and L0 found 20 of 20 stops. The native kernel has SHA-256 c5120905ca601ab967fb91ec456584c2a28ac20b47eee0b95ff3b22d0cfe18aa, the prelinked one c6cff688aa67c744589fa1569cac02a636f995225d2f0c2b757f55bc19fc475b.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/linux-kernel.md)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/prelink.py KEEP &amp;&amp; python3 tools/kernel_boot.py KERNEL --report REPORT &amp;&amp; python3 tools/stop_test.py KERNEL --report REPORT</code>. Revision: `4046c197a2197ea20b896fa82cdc54b9933672e3`.
- `host`: [Local run on Linux without a linked log. With the components for the display the native kernel has 25,029,088 bytes, SHA-256 013ae433d4c6310cf7f4cbb5fc30dae136ee6e80ffd76df2b3c0ebbd38ff96ac, and the prelinked one 93,224,960 bytes, SHA-256 5e94b8a5b8eca3cafa9d698935930bc2e25094f188e732461c38c09562dcf9d4, with 291 reviewed pairs and no gap.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/prelink-check.md)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/prelink.py KEEP</code>. Revision: `566b4744d1ad8ca1b54571abf0f1e32a40eaad44`.
- `host`: [links/BootRecord is gone from the board archive, which still compiles for the kernel. All tests pass on Linux with clang 19, apart from the one that needs a newer QEMU.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/build.py)
  Command: <code>python3 tools/check.py</code>. Revision: `8d05eaf87db6051f477759b0e2b5c902f1590d66`.
- `host`: [The SoC kits are pinned at bcfede8. All tests pass with the registers of the AW86938S and the files for the sensors: 636 tests, 57 of them skipped without private inputs.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53287885745/job/165025427790)
  Command: <code>python3 tools/check.py</code>. Revision: `8d86d319536493244c5b17e4b641a65e3f3985e6`.
- `host`: [links/Haptic is part of the board archive and compiles for the kernel. 626 tests pass, 57 of them skipped without private inputs.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53284519933/job/165014676884)
  Command: <code>python3 tools/check.py</code>. Revision: `ba33aad4a3e1bd47b99a00f236e6b627f55b5a5b`.
- `host`: [The SoC kits are pinned at c0aaafd. All tests pass, with the interfaces of the earpiece and the microphones of the phone and without the one of the speaker.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53282680136/job/165008781907)
  Command: <code>python3 tools/check.py</code>. Revision: `41442356a0f5f37090fe5d1f9b78575b6d5f64a4`.
- `host`: [The SoC kits are pinned at f0465e2. remote/SensorService, remote/SensorReports, ArtSensor and ArtRemote/Qmi are part of the board archive and compile for the kernel. 624 tests pass, 57 of them skipped without private inputs.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53282270477/job/165007466997)
  Command: <code>python3 tools/check.py</code>. Revision: `aeabd1690cd25c702501aa1fabfc3012022b3d6b`.
- `host`: [The SoC kits are pinned at 9f6a11d. remote/AudioService and ArtAudio are part of the board archive and compile for the kernel. All tests pass.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53278896509/job/164996788815)
  Command: <code>python3 tools/check.py</code>. Revision: `ae006bf3155eb878d1efe58a9c78325ec7a39f77`.
- `host`: [The SoC kits are pinned at 5b7fef6. remote/AdspService and the kits for images, calls of the secure world, the start of the ADSP, its mailboxes, GLINK messages and QRTR are part of the board archive and compile for the kernel. All tests pass.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53274616723/job/164983025164)
  Command: <code>python3 tools/check.py</code>. Revision: `257b8c2f8f28ce29a47527aa8c3850d1d92a8529`.
- `host`: [K2 to K5 pass at f333ae0 on GitHub's macOS 26 with an Intel processor, with patches/xnu/spawn-attributes-of-ios-27.patch. The native kernel has 25,582,464 bytes, SHA-256 b9a0e9b65beb8019a9eb10629030d48e2463bc2e16a3b89b41e1b725fd29286d, the prelinked one 93,847,552 bytes, SHA-256 922ae1b87b3ace85276237560d601ae713df4c5d56eeed1140c0bdefaeab145d. The reviewed pairs correct one automatic pair. S4.1, S4 and S5 pass in the same run with made-up volumes, so without launchd. The job on Apple silicon was cancelled without a runner.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53264220041/job/164949889810)
  Command: <code>python3 tools/prelink.py "$RUNNER_TEMP/k4"</code>. Revision: `f333ae07b1556421719614066a8eb63b6e7e0c7f`.
- `host`: [All patches still apply in order to the source of XNU ac9718fb with patches/xnu/spawn-attributes-of-ios-27.patch as the last one. 18 members of struct \_posix\_spawnattr and its size of 256 bytes are where libsystem\_kernel of iOS 27.0.1 24A446 for V57AP stores them, which was read from its code. The kernel of iOS copies 200 bytes of it, as this one does now. The structs that are passed on their own have the same sizes in both. The kernel compiled and prelinked on Linux: 93,208,576 bytes, SHA-256 0ca3f44aa0f9076928cb70586c132368206554aa13ba58f87fcecfd03a61682b.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_virtual_board.py)
  Command: <code>MDR_XNU=XNU python3 tools/check.py virtual_board</code>. Revision: `babcb7fbc7fbe78697ec99caa917348bd11093a4`.
- `host`: [K2 to K5 pass at a8589eb on GitHub's macOS 26 with an Intel processor, with patches/xnu/lockdown-mode-public-state.patch. The native kernel has SHA-256 5406173d01437867f770595853994e52038c919411ffe2480d308907db8cc9f6, the prelinked one SHA-256 bd0b918276a6b3a7afb6c89f732041342b73a9831a36e678d1be4bf7127a6073. The reviewed pairs correct one automatic pair. The job on Apple silicon was cancelled without a runner.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53259108408/job/164933785819)
  Command: <code>python3 tools/prelink.py "$RUNNER_TEMP/k4"</code>. Revision: `a8589eb6405bfb5fbe0b0a53e8807190a722fe93`.
- `host`: [The kernel of iOS 27.0.1 for V57AP has 2,232 sysctls. The prelinked kernel lacked 311 of them and lacks 310 with patches/xnu/lockdown-mode-public-state.patch, which applies after the other patches and compiles on Linux. In the shared libraries of SystemOS 72 of the 311 names were found. Of those in /usr/lib/system, which every program loads, only vm.debug\_range\_enabled is left. Programs outside of the shared libraries and names that are put together at run time were not searched. tests/test\_sysctls.py checks the tool on made-up kernels.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/sysctls.py)
  Command: <code>python3 tools/sysctls.py KERNELCACHE KERNEL</code>. Revision: `d94a57f6607f0f51b510995c26861c6f827aa930`.
- `host`: [K2 to K5 pass on macOS 26 with Intel, with the data mount of UniXNU, MdrDataTest.o and the components that launchd needs. The native kernel has 25,582,256 bytes, SHA-256 eb3ffa6c3f3c9803148cc12a155036ca2b8f726c4c850877937c580d124a01af, the prelinked one 93,847,552 bytes, SHA-256 27185b3c425c452e12e4fe3d95314c92a0585b773f969669a54e56504779d41b. The reviewed pairs correct one automatic pair.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53247145022/job/164895861580)
  Command: <code>python3 tools/prelink.py "$RUNNER_TEMP/k4"</code>. Revision: `0532e34a99f7f7fce3d2acab41355818e347de12`.
- `host`: [Local run on Linux without a linked log. With the data mount of UniXNU, MdrDataTest.o and the writes of the storage, K2 passed and the prelink has no gap: 93,208,576 bytes, SHA-256 e1d0c3b7cb7eb803184f98e7c54c066cfa0ffbffec00cdf33b34ea5cb643e34a.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/data-volume.md)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/prelink.py KEEP</code>. Revision: `c442d076de88e6a6e3818e543f141573a6761a4b`.
- `host`: [The prelink with IOStorageFamily and APFS as roots has no gap on macOS 26 with Intel. The reviewed pairs correct one automatic pair there. 93,831,168 bytes, SHA-256 c2d319530141c02fa19a4dc4b7c2acb6610ff62ba919cc1f20988a5201097b4d. K5 passed with the same file.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53234324064/job/164854577132)
  Command: <code>python3 tools/prelink.py "$RUNNER_TEMP/k4"</code>. Revision: `c29d0c2d0bb46f2f57125fdcebb6e8f0bc98cfef`.
- `host`: [Local run on Linux without a linked log: the prelink with the sandbox, AppleMatch, AppleFSCompressionTypeZlib and AppleMobileFileIntegrity as roots has no gap with 202 reviewed pairs, 13 of which correct the matcher. 93,192,192 bytes, SHA-256 5a2fb5fdcb69dfd457faf838639d0f5d1c78832dd41f49025cd5cae90fecec16, 14 components with code.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/prelink-check.md)
  Command: <code>python3 tools/prelink.py OUT</code>. Revision: `c29ada09c18c7ff5c09ee08bccd30590908a076a`.
- `host`: [Local run on Linux without a linked log. With IOStorageFamily and APFS among the roots and 195 reviewed pairs the prelink had no gap. The native kernel SHA-256 e80bcd8522af045efbf154df9e05fde94bdab21f5fb6143bb52bacaa925f3fe2 gave 93192192 bytes, SHA-256 c35710379993632af03150952c152dbb85ef314919f5d9e475354776a3cee0fa.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/linux-kernel.md)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/prelink.py KEEP</code>. Revision: `7bf106106bc1f6d432fcb90efaa3a3d09bdb2d45`.
- `host`: [K2, K3 and K4 passed with Xcode 26.6 on macos-26-intel. The native kernel has 25527144 bytes, SHA-256 a3884e7d3db886ce370d88d56be1f168e8de16a0939cd7c9e488350c157e1197. The prelinked one has 93814784 bytes and the same span, SHA-256 14ee56614d843b15f244e9005516f718221e338dfc7c752991880e8e08365d97, without a missing pair. The reviewed pairs corrected one automatic pair, PAGE\_SHIFT\_CONST. --allow-missing was not used.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53222433622/job/164816057511)
  Command: <code>python3 tools/prelink.py KEEP</code>. Revision: `2a3a5c051ccebfb9a413761e8e3036bc538ebff9`.
- `host`: [Xcode 26.6 on macos-26-intel built the tools, the firmware with the same SHA-256 as on Linux, and started the made-up kernels without a skipped test. The native kernel has 25509848 bytes, SHA-256 ec65e7eb11d423db17b7aa080da6b3bc01120eb6ebb3939110fdba8b3e130a40, and the CPU subtype 0xc0000002. K2 and K3 passed. K4 stopped before the image was written: for 0xfffffe000b26529c the kit took the destructor of OSMetaClassMeta and the reviewed table had that of OSMetaClass. The table was wrong and is corrected. It was the only difference. K5 did not run.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53216022218/job/164795516132)
  Command: <code>python3 tools/prelink.py KEEP</code>. Revision: `741cdf1d110ab3d2d4e54117fbbe5a400c28a29e`.
- `host`: [Local run on Linux without a linked log, with a toolchain that tools/linux\_toolchain.py built from scratch in 12 minutes and checked. The native kernel has 24812920 bytes, SHA-256 00c04ee5bdec2e79cb32579eb87664848b80dfa0adc587c02fd587245d974717, and the CPU subtype 0xc0000002. K2 and K3 passed. The prelink with the reviewed pairs had no gap and wrote 93192192 bytes, SHA-256 133d1c5201e8fe04a4e2353a946f8dbf1ce94a13bde5d781197fed612e885a13, which tools/prelink\_check.py passed, also with the later checks of a9a6ab9.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/linux-kernel.md)
  Command: <code>python3 tools/linux_toolchain.py PREFIX &amp;&amp; python3 tools/link_kernel.py &amp;&amp; python3 tools/prelink.py KEEP</code>. Revision: `2408a8739a6a9787d492ce7972712882f318c9c0`.
- `host`: [The SoC kits are pinned at bcfede8. remote/SensorFiles, ArtRemote/Rpc and ArtRemote/Files are part of the board archive and compile for the kernel.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/build.py)
  Command: <code>python3 tools/check.py sensor_files</code>. Revision: `a8ff325231dabf8249903c116db0ff4736807032`.
- `host`: [links/Haptic is part of the board archive and compiles for the kernel. It calls only links/ChipBus.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/build.py)
  Command: <code>python3 tools/check.py haptic</code>. Revision: `b57a3de20075da0e7f48d743c3403edfbfe155e2`.
- `host`: [links/FileMap and links/Sha256 are part of the board archive and compile for the kernel.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/build.py)
  Command: <code>python3 tools/check.py</code>. Revision: `833146fc0fc935a596ba02170114357a27ec28df`.
- `host`: [links/StorageDisk is part of the board archive and compiles for the kernel.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/build.py)
  Command: <code>python3 tools/check.py</code>. Revision: `7e3cd4a22c7f16ec173ff65763c322daebdd27dd`.
- `host`: [With links/PartitionTable.c in libmdr.a, 385 of 431 tests passed on Linux with clang 19.1.1 and Python 3.13, and 46 were skipped without their inputs.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `7327b3c58864301e8c5b96b68c3c73dfe0296941`.
- `host`: [Local run on Linux without a linked log. The header of IOGraphics came from a local copy and a comment in board.toml was another. The native kernel, 24792496 bytes, SHA-256 f1f5c2afd6c8aab55d3a5d903578729f268710cf036401e865558d29d1f4f7c9, and K3 passed. The prelink used 139 reviewed pairs, corrected seven automatic ones and stopped with four addresses and four references, all in Image4. --allow-missing was not used. The earlier run lacked 238 addresses.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/prelink-check.md)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/hid_target.py --apple /path/to/extracted-ipsw --work WORK &amp;&amp; python3 tools/prelink.py KEEP</code>. Revision: `826db44b754e3e4f2220f0fed9961c2279e966d4`.
- `host`: [Xcode 26.6 on macos-26-intel compiled the native kernel with all three patches of patches/xnu, 25507056 bytes, SHA-256 8d79ac28946c463e7428806e3e8b10556c1e1eac37ee89a5bf4d937ad82010c8, and K2 and K3 passed. \_\_TEXT\_EXEC with \_\_KLD has 10731520 bytes and \_\_DATA\_CONST with \_\_LASTDATA\_CONST has 1294336, both within the limits of the prelink. The RELEASE reference kernel built. The prelink stopped with 15 addresses without a counterpart and 15 references, in AppleARMPlatform, AppleMobileFileIntegrity, AppleImage4 and Image4.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53197810473/job/164737777819)
  Command: <code>python3 tools/prelink.py KEEP</code>. Revision: `168e7caaa1c2027b7cf5fd63ab3dcb1c91c8b1b2`.
- `host`: [Local run on Linux without a linked log: the reference kernel built and the prelink of the native kernel edb70e51 stopped with 238 addresses without a counterpart and 608 references in 13 components. All 15 addresses of the macOS job are among them. --allow-missing was not used and no pair was added.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/linux-kernel.md)
  Command: <code>python3 tools/prelink.py KEEP</code>. Revision: `83983e498c7337672de8679438acc71e01b4e6cc`.
- `host`: [Local run on Linux without a linked log: clang 24.0.0git of LLVM 58c46bae2118 with the patch of this repository and ld64-956.6 linked a native arm64e DEVELOPMENT MH\_EXECUTE of 24788216 bytes, SHA-256 edb70e514ac239ad43d5e745964a962967c829f1d3b1345758fe6419cfbf3029. Both board archives and all four IOKit objects appeared in the map. All 62 expected symbols were defined, 51 thunks matched the source table and the kernel had no undefined symbols. Another link of the same tree had the same size and another digest.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/linux-kernel.md)
  Command: <code>python3 tools/link_kernel.py</code>. Revision: `83983e498c7337672de8679438acc71e01b4e6cc`.
- `source`: [The offline K4 checker reads back a prelinked fileset and its record: components, address and file ranges, 16 KiB alignment, digests and the remaining space. It refuses native-only and allow-missing output and gives no verdict without a limit for the loaded span.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/prelink_check.py)
- `source`: [The decompressed V57AP KernelCache matches SHA-256 349c4692a6a85df0d396681f28d2d48dc04b95c6d60df0f94d84501e3d0c57e3. Its 301 entries and 1209 mapped component segments meet the placement rules of the checker. With a made-up native kernel, the pinned emitter placed the real components in 11 of 15 size combinations and refused four oversized kernels. All 11 images passed the structural checks in memory and were refused as a whole for unpaired functions. Throwaway scripts outside the repository called the functions of tools/prelink\_check.py for this. No V57AP component was prelinked with the kernel of K2.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/prelink-check.md)
- `host`: [Xcode 26.6 linked a native arm64e DEVELOPMENT MH\_EXECUTE of 25505440 bytes, SHA-256 eb820cad54f7e2880359b1c96e5269e28abfe497a272f34e9356575e41feee14. Both board archives and all four IOKit objects appeared in the map. All 62 expected symbols were defined and the kernel had no undefined symbols.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53182488334/job/164689181279)
  Command: <code>python3 tools/link_kernel.py</code>. Revision: `c3d0cdff7416c5e07ef9e9486bf9e1903372e578`.
- `host`: [On Ubuntu 24.04, 224 of 255 tests passed and 31 were skipped without private inputs or QEMU.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53182488330/job/164689180975)
  Command: <code>python3 tools/check.py</code>. Revision: `c3d0cdff7416c5e07ef9e9486bf9e1903372e578`.
- `host`: [Local run without a linked log: a clean Windows checkout passed 245 of 255 tests, including the charging emulator, mkbootimg and the standalone guest with synthetic arguments. The ten that need UEFI were skipped there and passed in the separate Firmware job.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `c3d0cdff7416c5e07ef9e9486bf9e1903372e578`.
- `host`: [After compiling ArmCpu without the seven optional imports, the native kernel linked and passed staging checks. The subsequent map reader failed decoding byte 0x86. It now reads only the object list in binary mode.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53180602145/job/164683227298)
  Command: <code>python3 tools/link_kernel.py</code>. Revision: `0fb338e245d350e68845fd4adfe4fef8aa9c4bcc`.
- `host`: [On Ubuntu 24.04, 222 of 242 tests passed and the 20 private charging tests were skipped. This includes the layout and target HID checks on synthetic inputs.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53180932405/job/164684262527)
  Command: <code>python3 tools/check.py</code>. Revision: `df90cf199c124e6b9cf91a1ac4bf2a070404584b`.
- `host`: [Local run without a linked log: all 242 tests passed on Windows with mkbootimg and the charging modules.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `df90cf199c124e6b9cf91a1ac4bf2a070404584b`.
- `host`: [The checks of the native kernel refuse another Mach-O type, objects for another target and sources of another revision. The Firmware workflow now starts for every tool and input that its tests use. On Linux with clang 19.1.7 and Python 3.13, 229 tests passed and 32 were skipped without their inputs.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_iokit.py)
  Command: <code>python3 tools/check.py</code>. Revision: `d26c46630fcbfa50e0b98d412c0ed5813c04df84`.
- `host`: [The first final link failed on seven optional weak imports in ArmCpu. The board archives and IOKit objects compiled, with no unresolved Madrid symbols in the linker diagnostic.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53178793101/job/164677508844)
  Command: <code>python3 tools/link_kernel.py</code>. Revision: `00588bd363f5099c6d5a86c96d23dd56deef46aa`.
- `host`: [On Ubuntu 24.04, 192 of 212 tests passed, including the 37 new offline checks, and the 20 that need private charging modules were skipped.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53179759526/job/164680540938)
  Command: <code>python3 tools/check.py</code>. Revision: `5b561463c58ea93336bf92761183a0bd390f277d`.
- `host`: [Local run without a linked log: all 212 tests passed on a clean Windows checkout.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `5b561463c58ea93336bf92761183a0bd390f277d`.
- `host`: [A clean Windows checkout passed 175 tests with AOSP mkbootimg android-16.0.0\_r1 and the local charging emulator inputs. The native link plan and rejection of missing map entries were tested on the host.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `00588bd363f5099c6d5a86c96d23dd56deef46aa`.
- `host`: [The 100 kernel patches of UniXNU and then the two of this repository apply in order to the source of XNU ac9718fb. They were not compiled.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/patches/xnu/series)
  Command: <code>MDR_XNU=XNU python3 tools/check.py virtual_board</code>. Revision: `4f520f2242606a8a246e735462455153b29cf158`.
- `host`: [The 100 kernel patches of UniXNU and then the three of this repository apply in order to the source of XNU ac9718fb. The stack code of the patched source ran on the host: the shift is 14, and the low bits of sp were the room on the stack at every depth, which they are not with 12 or 15. The steps of tools/prelink.py ran with a made-up kernel. 317 tests passed on Linux with clang 19.1.7 and Python 3.13, and 33 were skipped without their inputs. No kernel was compiled or prelinked.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/prelink-check.md)
  Command: <code>MDR_XNU=XNU python3 tools/check.py</code>. Revision: `d4281d8a1620688a514f9f634921c2dc9282f893`.
- `host`: [Xcode 26.6 on macOS 26.7.3 compiled the four arm64e iOS 27.0 objects against XNU 12377.121.6. The imports and definitions of the five digitizer calls matched. All 51 thunks and the deferred initializer were present.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53176428141/job/164670228207)
  Command: <code>python3 tools/setup.py &amp;&amp; python3 tools/iokit.py</code>. Revision: `b916caf72d8dae9cfe7ac69f15662901a74264c2`.
- `host`: [All 143 host tests passed on Windows, including the charging emulator. The IOKit recipe test compiled an arm64e sample with the host compiler. The macOS job checks the XNU objects separately, with the same target on Intel and Apple Silicon hosts.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `d4717d07279a99d60d8730dbe426311820f8aa49`.
- `host`: [All checks passed on Linux with clang 19.1.7 and Python 3.13. The 20 tests of the charging emulator, the seven of the firmware and the comparison with mkbootimg were skipped without their inputs.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `b92a69bedc519fdee829ef66fb6eb7bb04ba49d7`.
- `host`: [All checks passed on Windows with clang 19.1.5. The 20 tests of the charging emulator are part of them and need the vendor modules, which were present.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/testing.md)
  Command: <code>python3 tools/check.py</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.
- `host`: [All checks passed on Linux with clang 19.1.7 and Python 3.13. The 20 tests of the charging emulator were skipped without the vendor modules. mkbootimg was installed, as it is in the workflow.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/.github/workflows/check.yml)
  Command: <code>python3 tools/check.py</code>. Revision: `0fac2abe2a48b74685e33ab7c63dc0cd303d76fc`.
- `host`: [The macOS job applied the personality of MdrPeripherals and the PL011 console, linked a native arm64e kernel of 25506984 bytes, SHA-256 2bf2ed01b41cc29f0dff2d9e4c86b9057cd2b45ff0d2ce4cb380cec682d7f8b6, and its next step compared the 51 HID thunks of that kernel with IOHIDFamily of V57AP. All matched. The run uploaded no artifact.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53189435200/job/164711134272)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/hid_target.py --apple /path/to/extracted-ipsw --work build/unixnu/madrid/ios-27.0.1-24A446-v57ap/madrid</code>. Revision: `99e73479436de22d2fa5d05bbfa9d46f75f06063`.

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- For QEMU: EDK II at the commit in tools/firmware.py, clang, lld and LLVM 19, mtools and qemu-system-aarch64. On a Mac tools/boot\_tools.py makes them from pinned sources.
- The framebuffer and the device tree that the boot loader of OS4.0.37.0.XEOCNXM leaves.

### Configuration {#firmware-configuration}

- DarwinBoot is selected in board.toml. There is no \[firmware\] table yet.
- package/uefi/MadridPkg/MadridQemu.dsc is the platform for QEMU. It is started like the phone: a Linux image header, the device tree in x0 and a FAT volume as the initrd.
- package/uefi/MadridPkg/MadridPhone.dsc is the platform for the phone. It shares everything but the start, the log, the screen and the disk with the one for QEMU, and its files come behind it in the same image.

### Procedure {#firmware-procedure}

- Use python3 tools/firmware\_inputs.py to list the inputs and check local files as described in docs/firmware-inputs.md.
- Run python3 tools/firmware.py --setup --twice, then python3 tools/check.py firmware handoff with MDR\_FIRMWARE set to the absolute image path. See docs/testing.md.
- Run python3 tools/check.py virtual\_board for the board that XNU will get in QEMU. docs/virtual-board.md has the steps of K5 and what its log has to show.
- Run python3 tests/test\_kernel\_boot.py with MDR\_FIRMWARE set. Then python3 tools/kernel\_boot.py KERNEL --report REPORT --firmware IMAGE starts a kernel that tools/prelink\_check.py passed and ends with a verdict. Only exit status 0 is a pass.
- Follow tasks B1 to B3 in docs/roadmap.md.
- Run python3 tools/check.py phone\_firmware with MDR\_FIRMWARE set. It starts MADRID\_PHONE.fd from the same folder in a virtual machine with the addresses of the phone.

### Development findings {#firmware-findings}

- 512 MiB let the services of iOS start but not run: with SpringBoard the free memory was 334 of 32,768 pages. tools/kernel\_boot.py --memory gives XNU up to 16 GiB. The window then starts behind the log and the other reserved ranges, because the payload volume is filled up to there.
- ArmCpu sends the interrupt from one processor to another as one of the SPIs from 1004 on, which the GIC of QEMU does not have. With more than one processor the others then go on during a stackshot, and the kernel panics with not\_in\_kdp. tools/kernel\_boot.py --cpus adds armcpu-spi-ipi=0, which selects SGI 0.
- Modules of MadridPkg name a header of their own folder in angle brackets, because the source rules of tools/check.py look up quoted names in the include folders of package only. The firmware is the same either way.
- tools/preflight.py refuses a record without an answer on how the phone starts again after a stop and how it enters fastboot, but does not ask to try the keys. On the phone of the owner they cut all power on 2027-01-02.
- XNU goes on in the log of the firmware and can fill the whole ring. tests/phone\_board.py therefore reads it with unroll\(\) of tools/boot\_log.py, which puts the oldest line first.
- The Mu\_Basecore that UniXNU pins has no platform for QEMU, so this one uses EDK II of the same release. UniXNU and DarwinBoot are unchanged.
- UniXNURamDiskDxe takes the range of the initrd as it is. HandoffLib checks and reserves it first and hides the device tree from that driver if the range is not in free memory.
- If the default entry does not exist, UniXNU counts down and starts the first entry. The first entry of a payload has to be harmless.
- An image is the same from any folder once \_\_FILE\_\_, the names of the .pdb files and their identifiers are fixed and SOURCE\_DATE\_EPOCH is the commit time of UniXNU.
- A test on a phone starts from a record that tools/preflight.py accepts. No spare phone is asked for. The phone may be the only one of its owner, so the record has to name the release, the slot, a backup that was opened once, a copy of the partitions that no package has, the full update package, a day on which the phone can be missed, and the one fastboot boot command that the owner allowed. A phone that would start its other slot by itself after a failed load is refused. The boot loader decides this by the marks of boot\_a and boot\_b only. If both are unbootable, its menu gets the entry Boot to Alternate Slot, which starts the other slot without looking at its marks, so nobody may press a key on the phone then. Both were read in its code, not tried. boot.img of the vendor may go first, to learn whether the command works at all. Xiaomi lists packages for fastboot for four other regions of this phone and none for China, so the update package is what a recovery has. Its signed manifest names 67 images. It has no partition table and nothing of persist, the modem's own data, storsec, multiimgoem, misc or rescue. Nobody has written any of it back to this phone. tools/phone\_backup.py copies what the package lacks. It sends six commands that only read, compares size and digest of each copy with the phone, and has run on one phone without an error. The copies stay with the owner. An image with a kernel is refused until the one without showed its text on the screen or in the log of this phone.
- The boot loader turns its watchdog off when it hands over. Start of MadridPkg turns it on again with the time that the image states, and nothing feeds it. The place comes from qcom,msm-watchdog in the device tree of the phone, the registers and the clock of 32765 Hz from the public driver for SM8975. If it does not come, the firmware restarts the phone by itself, but a kernel that hangs does not.
- A bite of the watchdog is a restart after which the boot programs look at a mark for dumps, and the boot loader leaves that mark so that they would wait for a computer without end. So Start of MadridPkg first turns the stage for debugging off with 0xC2000109 and clears the mark with 0xC2000502, as the stock kernel does before a normal restart, and reads it back with 0xC2000501. Its place comes from qcom,dload-mode in the device tree. Only if it reads as cleared does the watchdog go on. Otherwise the start goes on without it, and the log and the screen of the image without a kernel say so.
- QEMU offers no secure world that answers such calls. tests/phone\_board/monitor.S stands in for it at EL3: with secure=on and no image for EL3, QEMU turns its own PSCI off, so the code also restarts the machine, with the PL061 of the secure world. With virtualization=on QEMU takes every smc itself and refuses what is not PSCI.
- ArmCpu 3c8744f takes a GICv3 only and uses the virtual timer, INTID 27. K5 needs gic-version=3. The guest of the handoff takes the same interrupt on a GICv3, and the physical timer on a GICv2 as in B1.
- patches/xnu has the IOKit personality of MdrPeripherals. It matches by the name of the node, so a tree with the node off starts nothing and logs nothing about it.
- XNU has a driver for the PL011 of QEMU. It needs PL011\_UART in BCM2837.h, serial=3 on the command line, /defaults/serial-device and AAPL,phandle on the serial port. The tree of the phone names no serial port.
- XNU finds an interrupt controller only by AAPL,phandle, which UniXNU does not write. The intc of the SoC tree has an interrupt, so the published tree of the phone makes IODTGetICellCounts read a null pointer at the start of IOKit. UniXNU recorded this fault on enchilada. Only the tree of the virtual board has the property so far.
- The 14 windows of MdrPeripherals are addresses of the phone, also in QEMU. None of them is a GIC, serial port or other device of the virt machine. 0x81c60000 and 0x82700000 are in its memory, so the window of XNU must not contain them.
- A DEVELOPMENT kernel allows preemption to be off for 120000 ticks of the timer, in osfmk/arm/preemption\_disable.c. That is 5 ms at 24 MHz and 6.25 ms at the 19.2 MHz of the phone, but 120 microseconds at the 1 GHz of the CPU max in QEMU. One kprintf takes longer there, and the kernel panics before it has a console. The virtual board has the rate of the phone, with cntfrq=19200000. virt.dts is the only place that names it, and tools/kernel\_boot.py refuses a CPU that runs at another rate than /cpus/timebase-frequency.
- A DEVELOPMENT kernel panics when interrupts are off for 625 microseconds or preemption for 6.25 ms of real time. In QEMU, on a busy machine, the prelinked kernel had 6.1 and 9.9 ms and panicked in two of two runs before the line of MdrPeripherals. tools/kernel\_boot.py passes ml-timeout-global-scale=100, so the limits stay in force for a kernel that hangs. The phone must not get this argument.
- A kernel for iOS waits 60 seconds for the root device and then panics, so without a disk tools/kernel\_boot.py watches for 45 seconds after the line of the driver. AMFI would panic after about 30. With a disk it also waits for the lines of the mount, in their order and for the same volume, and the only panic that it accepts is the one about the root that is not authenticated. With the roots of the trees it waits for both volumes and for launchd, and accepts only the end of a program with EROFS.
- The CPU max of QEMU has virtual addresses of 52 bits. A DEVELOPMENT kernel asserts in osfmk/vm/vm\_sanitize.c that there are none, as soon as a program asks for memory, so the virtual board has a cortex-a710. Whether the CPUs of the phone have them was not read.
- DarwinBoot hands over the trust caches of kernel.macho.trustcache only if /chosen/memory-map has the placeholder TrustCache. XNU takes the first module as the one of the system, so that of the image OS comes first.
- UniXNURamDiskDxe reads a fixed mailbox at 0xa70ff000 before it looks at /chosen and does not check that the address is memory. A virtual machine with 1 GiB stops there with an exception, so it gets 2 GiB. On the phone this address belongs to the audio DSP, so the firmware for the phone has a disk driver of its own.
- ArmVirtPkg cannot start on the phone: it reads the first bank of /memory only, ignores reservations before the MMU is on and has 32 KiB for a device tree of 1.2 MB. Start of MadridPkg reads every bank, takes the reservations out and maps nothing else.
- DarwinBoot takes the first free range that is large enough. With several banks that was another one than the Apple device tree names, so the firmware for the phone only offers the bank that the image states.
- The boot loader of the phone writes the place of its picture into /reserved-memory/splash\_region. Its display driver uses BGRX8888 with a stride of the width times four, 4832 bytes.
- The payload for QEMU and for the phone comes from volume\(\) in tools/qemu.py. It gives the same bytes with mtools 4.0.43 and later and on every file system.
- The modules that were built for pages of 16 KiB are in the fragment 16K of vendor\_boot, 438 of them. Those for the GPU, the cameras, video and the Wi-Fi host exist for pages of 4 KiB only and use the page and DMA functions of Linux, so they cannot run in the kernel of iOS as the charging modules do.
- The public source of Android prints the last values of each sensor between two fixed lines of dumpsys sensorservice. Reading 27 of docs/phone-tasks.md uses that to compare direction and unit. On the phone it prints only the three oldest events of each buffer, so a position has to be held for more than ten seconds first.
- Start of MadridPkg takes the address of the record of Android in x1, which the boot loader leaves at zero. It compares the address with the one in the image and the first 8 bytes of both parts, and takes the memory out of what the DXE core hears about. If the boot loader started the image, it clears the first page, so that XNU cannot find the pass of an earlier start.
- QEMU does not report a restart that happened before qmp\_capabilities. tools/qemu.py therefore starts the machine stopped and continues it after that.

### Completion criteria {#firmware-completion}

- The firmware builds, shows its menu in QEMU and hands the kernel a memory map that keeps every reserved region.

### Current limits {#firmware-limits}

- Only synthetic Apple inputs were checked. The two unpinned trust caches cannot pass verification.
- User space was seen up to the first services that launchd starts, on Linux only. MdrPeripherals read no register of the phone, because no touch controller is confirmed. tools/boot\_tools.py and tools/firmware.py ran on Intel only.
- Both firmwares ran in QEMU only. The one for the phone uses what the boot loader leaves and has no driver for SM8975. Whether the panel shows what is written to its memory, and whether a watchdog is left on, is not known. The check of the record cannot tell whether an answer is true. Whether the boot loader of the phone accepts fastboot boot is not known.

### Next action {#firmware-next_action}

- Start the image without a kernel on a phone once its owner agreed to that one test \(B4\). Only if its text was seen, ask for the one with a kernel \(B5\).

### Evidence {#firmware-evidence}

- `host`: [MdrPeripherals with the event source that an interrupt of a touch controller uses still starts on the tree of the virtual board, and not on one that leaves it off. No controller runs there, so the source is never triggered.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_virtual_board.py)
  Command: <code>python3 tools/check.py virtual_board</code>. Revision: `06f8c2bb4d34fddea63f421566dcbb60328a4940`.
- `host`: [MdrPeripherals with the lines of the pins and of the other processors still starts on the tree of the virtual board, and not on one that leaves it off. The lines are not opened there.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_virtual_board.py)
  Command: <code>python3 tools/check.py virtual_board</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `host`: [The test of MdrPeripherals knows the header that package/iokit/Registers.h includes. Its result is the same.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_virtual_board.py)
  Command: <code>python3 tools/check.py virtual_board</code>. Revision: `609a801e0761d0f8e2d1a67140f47877ffdc50b7`.
- `host`: [The start of the board services on made-up IOKit classes still passes with the code of the GPU linked in.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_virtual_board.py)
  Command: <code>python3 tools/check.py virtual_board</code>. Revision: `40df95436d8766a62e4c088a9aa08d312ccacda2`.
- `host`: [Local run on Linux without a linked log. The prelinked kernel started in QEMU 10.0.13 with 4096 MiB and three processors, and the services of iOS ran for 60 minutes without a panic.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/kernel_boot.py)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --memory 4096 --cpus 3 --disk SYSTEM --root UUID --roots ROOTS --trust-cache TRUST --data DATA</code>. Revision: `566b4744d1ad8ca1b54571abf0f1e32a40eaad44`.
- `host`: [Local run with QEMU 10.0.13, without a linked log. All 12 tests passed. MADRID\_PHONE.fd with SHA-256 e289cf5472ceb2be812ec8e0d5b60fa52e2f3e524545c47defe4a620b07b3c50 kept a record of 13 MiB as it was up to the made-up kernel, cleared the pass of an earlier start, and stopped and restarted for a record at another place, with another beginning or in reserved memory.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_phone_firmware.py)
  Command: <code>python3 tools/check.py phone_firmware</code>. Revision: `229af7aa089f7b401040db9896974bba8b351776`.
- `host`: [Local run with QEMU 8.2.2, without a linked log. MADRID\_PHONE.fd with SHA-256 cab0b5914cbe27db1ba9292854d1f55ba6e9df40a31286e6e558138f03e50c7b cleared the mark for dumps through a stand-in for the secure firmware and turned the watchdog on, also when a call was interrupted. When one of the three calls was refused, had no effect, or the device tree had no valid place, the watchdog stayed off, and the image without a kernel restarted by itself in all 16 cases. Nobody has made these calls on a phone.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_phone_firmware.py)
  Command: <code>python3 tools/check.py phone_firmware</code>. Revision: `31b04ca06dd594cd344eb9b92a9e1bf703701e40`.
- `source`: [The row of the motor names docs/haptic.md. Its own driver makes the pulses and plays the waves of haptic\_ram.bin as taps.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/vendor-parts.md)
- `source`: [The complete package of OS4.0.37.0.XEOCNXM was read on a computer, without a phone. The digest of every partition that was taken out matched the one in the payload. The merged device tree and the 40 charging modules are those that the repository uses. The document names the firmware of every processor, the tuning files, what is missing because each phone has its own, and a route for every driver. It has the digests of 12 partitions and no content of them.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/vendor-parts.md)
- `source`: [Every question that only the phone can answer, with its command, the task that waits for it and whether it only reads. The paths come from the files of the same release. None of the commands ran on a phone. The last one counts the files that the list of the sensor registry names and that are not there, which decides whether the copy in memory can be used. What changes the phone is listed apart and needs the consent of its owner each time.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/phone-tasks.md)
- `host`: [Local run without a linked log: MADRID\_PHONE.fd got the stock tree with the 22 banks of a phone in QEMU 10.0.13, where only the address of the interrupt controller was changed. It offered DarwinBoot its own memory and the bank of 8 GiB and nothing else. The image for the phone reached the handoff from EL1 and EL2 in 2.8 seconds. With the Apple device tree of the virtual board XNU wrote the line of MdrPeripherals after 4.5 seconds. The public test has an empty and an unaligned bank too.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/phone-image.md)
  Command: <code>MDR_FIRMWARE=IMAGE python3 tools/check.py phone_firmware</code>. Revision: `a22c36608a5cd374a22c18f82a6c3884bd25f45f`.
- `host`: [Xnu.test\_spawn\_attributes takes struct \_posix\_spawnattr from the patched source of XNU and compares 18 members and the size with the places in libsystem\_kernel of iOS 27.0.1. It fails without the patch. The patches of this board still come last and apply in order.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_virtual_board.py)
  Command: <code>MDR_XNU=XNU python3 tools/check.py virtual_board</code>. Revision: `babcb7fbc7fbe78697ec99caa917348bd11093a4`.
- `host`: [With a volume for data the verdict needs the end of the early boot and the first service, and no panic is expected any more. The end of launchd with SIGABRT, which was the expected end before, is a failure. Each missing line has its own reason. The programs of the test run with QEMU 10.0.13.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_kernel_boot.py)
  Command: <code>python3 tools/check.py kernel_boot</code>. Revision: `d94a57f6607f0f51b510995c26861c6f827aa930`.
- `host`: [Every step that starts QEMU on the macOS job, now also the one that cuts the power of the data volume, finds its programs in the folders of tools/boot\_tools.py. Only the test that is compiled for the Mac itself takes the clang of Xcode.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_boot_tools.py)
  Command: <code>python3 tools/check.py boot_tools</code>. Revision: `c442d076de88e6a6e3818e543f141573a6761a4b`.
- `host`: [On Ubuntu 24.04 two builds in other folders gave the same images, MADRID\_QEMU.fd with SHA-256 a301fc44c858c5a8a5bcd9c6110ffc325aa1a6a04405949a2a3676bafcdb238b and MADRID\_PHONE.fd with ee3651711564df3b788a4bc5343571f211495929e7c2ac58bdff9b6f439737a5. In a virtual machine with the addresses of the phone the second one started the ARM64 guest from EL1 and EL2, left every reservation alone and stopped with a reason on damaged images and other memory.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53238869670)
  Command: <code>MDR_FIRMWARE=build/uefi/MADRID_QEMU.fd python3 tools/check.py firmware phone_firmware</code>. Revision: `a57d1089704175fc9ae2c5e263d95e3ce602dc02`.
- `host`: [The verdict with trees needs both volumes authenticated and mounted read-only, and then the first line of launchd. Each missing line, another order, another device and every other panic than the end of a program with EROFS is refused with its own reason. DarwinBoot takes a made-up trust cache and refuses a damaged one. The programs of the test run with QEMU 10.0.13.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_kernel_boot.py)
  Command: <code>python3 tools/check.py kernel_boot</code>. Revision: `c29ada09c18c7ff5c09ee08bccd30590908a076a`.
- `host`: [Local run on Linux with QEMU 10.0.13. The kernel with the storage of the virtual board still passes K5 without a disk: the controller does not start, MdrPeripherals matches and nothing is published.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/virtual-board.md)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --firmware MADRID_QEMU.fd</code>. Revision: `7bf106106bc1f6d432fcb90efaa3a3d09bdb2d45`.
- `host`: [K5 passed in the same job. The prelinked kernel of that run started in QEMU 10.0.13 with the firmware a301fc44c858c5a8a5bcd9c6110ffc325aa1a6a04405949a2a3676bafcdb238b, wrote Darwin Kernel Version 25.5.0 and the line of MdrPeripherals, and no panic followed for 45 seconds. MdrPeripherals found no confirmed touch controller and read no register. The virtual board has no disk. The runner with Apple silicon did not start the job.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53222433622/job/164816057511)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --firmware IMAGE</code>. Revision: `2a3a5c051ccebfb9a413761e8e3036bc538ebff9`.
- `host`: [Local run without a linked log: the prelinked kernel that Linux built, SHA-256 133d1c5201e8fe04a4e2353a946f8dbf1ce94a13bde5d781197fed612e885a13, started in QEMU 10.0.13 through the firmware a301fc44c858c5a8a5bcd9c6110ffc325aa1a6a04405949a2a3676bafcdb238b. It wrote Darwin Kernel Version 25.5.0, loaded AppleImage4 and AMFI, entered IOKit and matched MdrPeripherals, which wrote that no touch controller is confirmed. No panic followed for 45 seconds, and the exit status was 0. Another build of the same source passed three of three starts, and without ml-timeout-global-scale it panicked in two of two on a busy machine. It is no pass of K5 for the kernel of the macOS job.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/virtual-board.md)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --firmware IMAGE</code>. Revision: `2408a8739a6a9787d492ce7972712882f318c9c0`.
- `host`: [Local runs without a linked log: a native DEVELOPMENT kernel that Linux built with XNU\_KERNEL\_CHAINED\_FIXUPS=0, for debugging only, started on the virtual board in QEMU 10.0.13. With the timer of 1 GHz it panicked in kern\_timeout\_try\_panic below cpu\_init and kprintf, before the serial console, in two of two runs. With cntfrq and timebase-frequency at 19200000 \(two runs\) and 24000000 \(one run\) it printed Darwin Kernel Version, went through the start of memory, scheduler, IONVRAM and the security policies and stopped in trust\_cache\_runtime\_init with image4 interface not available, which AppleImage4 provides after K4. The stacks were read with gdb. It has no component of V57AP, and this is not K5.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/linux-kernel.md)
  Command: <code>python3 tools/host.py build kernel --skip-prelink</code>. Revision: `83983e498c7337672de8679438acc71e01b4e6cc`.
- `host`: [The two UEFI builds matched. All seven firmware and five handoff tests passed. After ExitBootServices the standalone QEMU guest read a 256 MiB window, an ADT of 12464 bytes and a 1024 x 768 framebuffer, verified a 16 KiB mapping and received timer PPI 30. The loader rejected a truncated ADT and the guest rejected a wrong command.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53182488416/job/164689181283)
  Command: <code>MDR_FIRMWARE="$PWD/build/uefi/MADRID_QEMU.fd" python3 tools/check.py firmware handoff</code>. Revision: `c3d0cdff7416c5e07ef9e9486bf9e1903372e578`.
- `source`: [The B1 payload is a standalone ARM64 program. QEMU supplies a linear framebuffer, GICv2 and a CPU with 16 KiB page support. The host checks the handoff against guest memory and a screen capture.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_handoff.py)
- `host`: [All 41 Xiaomi files matched their pinned SHA-256 digests. Synthetic Apple manifests exercised version, identity and path checks. Missing pins remain unverified. Later, with python3 tools/firmware\_inputs.py --apple /path/to/extracted-ipsw at b09c11d8a98e05f9d313b547003787a88bc4b399, the real V57AP BuildManifest.plist led to one KernelCache in both customer installs, and kernelcache.release.v57 matched its pinned SHA-256. The DeviceTree and the two trust caches were not checked against real files.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/firmware-inputs.md)
  Command: <code>python3 tools/firmware_inputs.py --stock /path/to/stock &amp;&amp; python3 tools/check.py firmware_inputs</code>. Revision: `5b561463c58ea93336bf92761183a0bd390f277d`.
- `host`: [QEMU showed the menu of UniXNU on a screen of 1208 x 2624 and in a plain framebuffer, and took keys. Without a kernel or with a damaged one DarwinBoot refused and the menu came back without a countdown. Without a valid payload the firmware switched the machine off. An initrd outside of free memory was not used. All 17 deliberate faults in the platform were found.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_firmware.py)
  Command: <code>python3 tools/check.py firmware</code>. Revision: `b92a69bedc519fdee829ef66fb6eb7bb04ba49d7`.
- `host`: [Builds in folders of different length gave the same image with Debian clang 19.1.7, SHA-256 a301fc44c858c5a8a5bcd9c6110ffc325aa1a6a04405949a2a3676bafcdb238b. No module names a folder of the build machine.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/.github/workflows/firmware.yml)
  Command: <code>python3 tools/firmware.py --twice</code>. Revision: `b92a69bedc519fdee829ef66fb6eb7bb04ba49d7`.
- `host`: [On a made-up phone in a folder the backup copied every partition that the update package lacks and both partition tables of a disk, and the commands that it sent only read. A wrong phone, no root, a missing partition, a short copy, a disk without a table and another boot in flash are refused or reported. A partition that changes during each copy is named. Given the partition list that a phone had answered before, it chose all five partitions that the phone cannot do without, none above its limit and none twice. The owner then ran it on a phone with OS4.0.37.0.XEOCNXM: every chosen partition and every partition table was copied, and all digests were the same on the phone. Nothing was ever written back.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_phone_backup.py)
  Command: <code>python3 tools/check.py phone_backup</code>. Revision: `798f4ac269ed9a879fec42301de600059e2f3d04`.
- `host`: [A complete made-up record passes. It is refused without any single one of its 23 fields, with a wrong answer, a wrong file or any other command, for a phone whose other slot could start by itself, and with a partial or other update package or one whose payload.bin has not the SHA-256 in tools/phone.toml. The partial one of this release from the server of Xiaomi is refused as well. boot.img of the vendor is accepted by its digest in tools/phone.toml.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_preflight.py)
  Command: <code>python3 tools/check.py preflight</code>. Revision: `0d1db5e10c18b9a7e03971f10508c4196f38435f`.
- `host`: [The device tree of the virtual board agreed with QEMU 10.0.13, virt with GICv3 and the CPU max. It converted to an Apple device tree that meets the conditions of ArmDTPlatform and ArmCpu. On stand-ins for IOKit MdrPeripherals mapped its 13 windows, read no register and stopped after one line. 12 of 13 tests passed, and the one for the missing IOKit personality was skipped. 13 deliberate faults in copies of the tree, the driver and the tools were found. XNU did not run.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/virtual-board.md)
  Command: <code>python3 tools/check.py virtual_board</code>. Revision: `f04036a09d005e981302ee632d7ba7fb7078138a`.
- `host`: [The 102 kernel patches applied in order to XNU ac9718fb. The personality selects one node of the virtual board and none of the published tree. The serial driver of XNU, built into a program of its own, found the PL011 in the Apple device tree of the virtual board and wrote to it in QEMU 10.0.13. Loaded without UEFI, the guest of the handoff took INTID 27 on a GICv3 and still INTID 30 on a GICv2. All 16 tests of the virtual board passed. The 4 handoff tests that need UEFI were skipped. 17 deliberate faults in a copy were found. No kernel was built and XNU did not run.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/virtual-board.md)
  Command: <code>MDR_XNU=XNU python3 tools/check.py virtual_board handoff</code>. Revision: `4f520f2242606a8a246e735462455153b29cf158`.
- `host`: [With patches/xnu/kernel-stack-shift.patch as the third patch of this repository, all patches still apply in order, and the tests of the virtual board pass.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_virtual_board.py)
  Command: <code>MDR_XNU=XNU python3 tools/check.py virtual_board</code>. Revision: `d4281d8a1620688a514f9f634921c2dc9282f893`.
- `host`: [Xcode 26.6 on macOS 26.7.3 \(x86\_64\) compiled and linked the native kernel with both patches of patches/xnu, SHA-256 2bf2ed01b41cc29f0dff2d9e4c86b9057cd2b45ff0d2ce4cb380cec682d7f8b6. The kernel did not start.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53189435200/job/164711134272)
  Command: <code>python3 tools/link_kernel.py</code>. Revision: `99e73479436de22d2fa5d05bbfa9d46f75f06063`.
- `host`: [On Ubuntu 24.04 the guest of the handoff got the device tree of the virtual board through UEFI and DarwinBoot on a GICv3 and took INTID 27.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53189435251/job/164711133890)
  Command: <code>python3 tests/test_handoff.py -v</code>. Revision: `99e73479436de22d2fa5d05bbfa9d46f75f06063`.
- `host`: [Made-up kernels went through the pinned emitter, prelink\_check.py, UEFI, DarwinBoot and tools/kernel\_boot.py in QEMU 10.0.13. The exit status was right for a pass, a panic before and after the line of the driver, a restart, no line of the driver and no output. With 110 MiB of padding the window of 512 MiB began at 0x51004000. All 15 tests passed, and 354 tests in all with 22 skipped on Linux. 29 deliberate faults in a copy were found. tools/firmware.py still gives SHA-256 a301fc44c858c5a8a5bcd9c6110ffc325aa1a6a04405949a2a3676bafcdb238b. XNU did not run.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/virtual-board.md)
  Command: <code>MDR_FIRMWARE=IMAGE MDR_XNU=XNU python3 tools/check.py</code>. Revision: `5372ceaf95fa90e6215a81c854331d126771cd6a`.
- `host`: [A log is judged by its finished lines only. Before, half an address in the log of DarwinBoot could fail a good start, and test\_serial\_port failed once in 12 runs under load. Afterwards it passed 12 times with four runs at once. 357 tests, 22 of them skipped, on Linux. 6 more deliberate faults were found. XNU did not run.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_kernel_boot.py)
  Command: <code>MDR_FIRMWARE=IMAGE MDR_XNU=XNU python3 tools/check.py</code>. Revision: `9621aeed1171c2ad10a4767b2ff7c01da21e4c18`.
- `host`: [With the timer at 19.2 MHz in QEMU 10.0.13 the countdown of the firmware took its 4 seconds, the guest of the handoff got the device tree and INTID 27 on the GICv3, and the made-up kernels gave the same verdicts as before. The command refuses a CPU at another rate than the device tree. 397 tests in all on Linux, 22 of them skipped. Eight deliberate faults in the clock were found.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/virtual-board.md)
  Command: <code>MDR_FIRMWARE=IMAGE MDR_XNU=XNU python3 tools/check.py</code>. Revision: `bb8d5d716f7edb456593f61419a2a25a3e740980`.
- `host`: [Local run without a linked log: the kernel for debugging of docs/linux-kernel.md, SHA-256 b391b87077379cb76c037bfc7b4831848401360647d93598c9fccc49ed177768, was started with the code of tools/kernel\_boot.py. With the timer at 1 GHz nothing followed the handoff for 40 seconds. With the rate of virt.dts it wrote Darwin Kernel Version 25.5.0 and about 60 lines, then panicked with image4 interface not available. It has no component of Apple, so this is no pass of K5.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/virtual-board.md)
  Command: <code>kernel_boot.start(KERNEL, kernel_boot.adt(), FIRMWARE, BASE, kernel_boot.ARGUMENTS, 40, 0)</code>. Revision: `bb8d5d716f7edb456593f61419a2a25a3e740980`.
- `host`: [tools/boot\_tools.py built QEMU 10.0.13, mtools 4.0.51 and dtc 1.7.2 on macos-26-intel and took LLVM 19.1.7, in 11 minutes and 27 seconds. tools/firmware.py then gave SHA-256 a301fc44c858c5a8a5bcd9c6110ffc325aa1a6a04405949a2a3676bafcdb238b, the same image as on Linux. 11 tests of the virtual board passed in this QEMU. 8 tests of tests/test\_kernel\_boot.py were skipped since fdtput was missing, which stopped the job before the kernel.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53212152373/job/164783289866)
  Command: <code>python3 tools/boot_tools.py "$RUNNER_TEMP/boot-tools"</code>. Revision: `669982d3f4f1920f84ac4b09b1b32b7f4b395381`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Eight CPUs, GICv3 and the 19.2 MHz timer, described in dts/sm8975.dtsi of the SoC repository.

### Configuration {#cpu-configuration}

- dts/madrid.dts includes the shared description. CONFIG\_XNU\_ARM\_DT\_PLATFORM and CONFIG\_XNU\_ARMCPU are set.

### Procedure {#cpu-procedure}

- Run python3 tools/check.py in the SoC repository, which compiles the description and checks CPUs, interrupt controller and timer.

### Development findings {#cpu-findings}

- The static link needs explicit handling of seven unprovided weak imports in ArmCpu. tools/armcpu.py compiles a temporary copy with those presence checks set to false and rejects any remaining reference.
- The interrupts of the pins, of the signals from other processors and of the PCIe port are extended SPIs from INTID 4096 on. The ArmCpu inside the pinned UniXNU dispatches INTID 32 to 1019 only, so tools/setup.py takes 84026df from https://github.com/UniXNU/ArmCpu/pull/20, which is not merged yet, and the build uses it in place of the submodule.
- Each of these interrupts is shared by many users through kits/ArtCore/Line.c of the SoC repository. The charging service and the ADSP sleep until an interrupt and look again after 10 seconds and after one second. Three lost interrupts or 32 without a cause in a row bring the polling back.
- The number of the interrupt for MSIs, 205, is an assumption. The stock device tree has no entry for the receiver in the PCIe port, and the one of the SM8650 has it in the same place behind the global interrupt. See docs/interrupts.md.

### Completion criteria {#cpu-completion}

- Every CPU starts, and timer and IPI work on each of them.

### Current limits {#cpu-limits}

- Platform sleep and PSCI idle callbacks are unavailable. The standalone guest used a single virtual CPU and its own timer driver. No CPU on the phone has been tested.

### Next action {#cpu-next_action}

- Start all eight processors, their timers and their interrupts on a phone \(H4\).

### Evidence {#cpu-evidence}

- `host`: [With ArmCpu 84026df and MdrInterrupts.o, macos-26-intel linked a native kernel of 25,851,544 bytes, SHA-256 7f7e405baf20caa47a961f99494fef13069c702dac27bbff203d6858823ea1fc, and a prelinked one of 93,880,320 bytes, SHA-256 467ef5fd62c6d67bebc8000d63456e64f67eb725fdda48fd4dcd5520dca79d2f. K2 to K5 passed in QEMU, which has no extended interrupts, and so did the steps of S4.1, S4, S5 and I1.8 and 20 of 20 stops of L0. The lines themselves ran on the simulated distributor only.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53316192494/job/165114217755)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/prelink.py KEEP &amp;&amp; python3 tools/kernel_boot.py KERNEL --report REPORT</code>. Revision: `cfa78f3cef6db6a4eb92656b154b475a39febd7b`.
- `host`: [The interrupt functions of ArmCpu 84026df ran on the simulated distributor of its own host test. Normal and extended interrupts reached their own handler, ended once, waited while masked without holding up others, and came afterwards. Pins of the TLMM, signals of the IPCC, MSIs and the loss of a PCIe link each shared one line: every event reached its user, also when it came again, late or after a user had left. A lost interrupt was found after the timeout, and a source that raised the line for nothing was masked. Without extended interrupts nobody got a line.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_interrupts.py)
  Command: <code>python3 tools/check.py interrupts board</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `host`: [ArmCpu compiled without the seven optional imports. The final native link and undefined symbol check passed.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53182488334/job/164689181279)
  Command: <code>python3 tools/link_kernel.py</code>. Revision: `c3d0cdff7416c5e07ef9e9486bf9e1903372e578`.
- `source`: [The board uses the CPU, interrupt and timer description of the SoC repository.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/dts/madrid.dts)

## Memory and DMA {#memory}

`host-verified`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- APPS SMMU at 0x2e00000 and the stream numbers of UFS, display, touch, PCIe, cameras and USB from the stock device tree.

### Configuration {#memory-configuration}

- package/power/SmmuOwner.c owns the APPS SMMU. Touch, PCIe and cameras get tables of their own. UFS and display keep the route of the boot firmware.

### Procedure {#memory-procedure}

- Run python3 tools/check.py boot\_layout memory\_map board smmu. See docs/memory-map.md for the offline stock FDT check and docs/boot-layout.md for the layout format.

### Development findings {#memory-findings}

- tools/boot\_layout.py writes the place of the log of XNU to /chosen/ram-log. It is not part of the memory that XNU gets, and XNU writes no log if the place touches its own memory.
- The pinned stock tree describes 64 fixed reservations, 12 dynamic requests and one IOVA-only entry. Its only nonempty memory declaration is fully reserved for LLCC TCM. The APPS SMMU, CMD-DB and SMEM windows match the board tables.
- The route that the firmware left for UFS must not be replaced. Another SM8975 phone lost its storage after such a change, so the code only reads and checks that route.
- The USB driver of V57AP hands over physical addresses, so its table maps all of DRAM to itself and nothing else.
- Every kernel.macho.adt that tools/boot\_layout.py made before 669e3a1 lacks AAPL,phandle. UniXNU 1fdfbc52 writes phandle only, and XNU finds an interrupt controller by AAPL,phandle only. The intc of the SoC tree has an interrupt itself, so XNU would read a null pointer in IODTGetICellCounts. The tool now adds the property and refuses duplicate handles and interrupts whose controller is not in the Apple tree.
- When two reservations overlap, tools/memory\_map.py names both and the addresses where they meet.
- A plan can name the DRAM banks that were read on the phone. They fill the one empty placeholder of the stock tree and nothing else. An entry may have no size or begin inside a page, as on the phone. XNU gets the bank of its window, the others may hold the firmware, the log and the screen.
- Two fixed reservations of the stock tree meet inside a 16 KiB page. That is allowed, since nothing here uses either of them. The screen and the log may take the reservations that were made for them.
- The boot loader of OS4.0.37.0.XEOCNXM wrote 22 banks, about 15.2 GiB, on the one phone that was read. All 58 fixed reservations with no-map are in none of them, and the other six lie whole in one. tools/boot\_layout.py refuses banks that do not fit to the tree in this way.
- The 12 dynamic requests have no address before an operating system places them. What Linux chose is no property of the phone, so a plan chooses its own places and the tool checks them.
- The board tree may name further reserved areas, such as the two of the ADSP. Each of them has to be in the stock tree with the same place and size.
- A plan may have a table record with the place where Android leaves the record of its file. tools/boot\_layout.py keeps it apart from everything else and writes it to /chosen/mdr-record. Without the table XNU starts from a partition.

### Completion criteria {#memory-completion}

- Each engine reaches its own buffers and nothing else, and faults are reported.

### Current limits {#memory-limits}

- The SMMU model cannot establish the firmware's DMA routes. Main DRAM is a placeholder in the stock tree, so every phone has to be read. The banks were read from Android and not at the moment of a handoff.
- XNU has not started with the Apple device tree of this tool. The payload step of UniXNU makes a kernel.macho.adt of its own, still without AAPL,phandle.

### Next action {#memory-next_action}

- Compare the banks with those that the firmware finds at the first start on the phone \(B5\).

### Evidence {#memory-evidence}

- `host`: [Local run without a linked log: the 22 banks that were read on a phone with OS4.0.37.0.XEOCNXM and the stock tree of this release gave a layout of kind handoff, with XNU in the bank of 8 GiB above 4 GiB and a window of 4 GiB. Before the change the tool refused the entry without a size, the one that begins inside a page and every reservation that is in no bank. Seven deliberate faults in the new checks were found.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/phone-image.md)
  Command: <code>python3 tools/check.py boot_layout memory_map</code>. Revision: `a22c36608a5cd374a22c18f82a6c3884bd25f45f`.
- `host`: [An overlap names the end of the first range and the start of the second. The checks themselves are unchanged. tools/prelink\_check.py uses the same function for the segments of a prelinked kernel.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_memory_map.py)
  Command: <code>python3 tools/check.py memory_map prelink_check</code>. Revision: `a9a6ab9a3432f66a9d84648323fef0a45aeaaf21`.
- `source`: [The layout tool protects all occupied 16 KiB pages, places the boot arguments and ADT after the loaded kernel, and reads back the encoded tree before writing either file.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/boot_layout.py)
- `host`: [In the Apple device tree of the published board the intc now finds itself as its interrupt controller, by the value of its phandle in the hardware tree. Four tests failed with the old tool. All 18 deliberate faults in the new code were found. A throwaway host program ran the lookup functions of XNU ac9718fb on stand-ins for libkern: the old tree ended in a null pointer at the intc and the new one did not. XNU did not run.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/boot-layout.md)
  Command: <code>python3 tools/check.py boot_layout virtual_board</code>. Revision: `669e3a1679c8f1a4e96e3bc8f15b06ac503ff075`.
- `host`: [The APPS SMMU window agreed across the stock tree, SoC, board and generated table. The inventory identified one DRAM placeholder and 12 dynamic bases as unknown.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/memory-map.md)
  Command: <code>python3 tools/memory_map.py /path/to/merged-0.dtb</code>. Revision: `5b561463c58ea93336bf92761183a0bd390f277d`.
- `host`: [Routes are kept, created and removed in order on the simulated SMMU, with every access damaged once.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/smmu.cpp)
  Command: <code>python3 tools/check.py smmu</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.
- `host`: [Deliberate faults in copies of the two tools showed checks without a test. New cases cover another or a second APPS SMMU, shifted slots of the driver's windows, misplaced blocks of the FDT, ranges below the DRAM bank, malformed ADT names and a profile that asks for another window. All inputs are synthetic.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_memory_map.py)
  Command: <code>python3 tools/check.py memory_map boot_layout</code>. Revision: `d26c46630fcbfa50e0b98d412c0ed5813c04df84`.

## Storage and root {#storage}

`host-verified`

### Hardware and dependencies {#storage-inputs}

- UFS host at 0x1d84000, its PHY at 0x1d80000, stream 0x60 and two pages of 16 KiB.

### Configuration {#storage-configuration}

- The node stays disabled and nothing calls the port yet. Only the virtual board has the node of package/iokit/VirtualStorage.cpp. board.toml has no \[userdata\] table because the partition differs between models.

### Procedure {#storage-procedure}

- Run python3 tools/check.py storage\_queue links partition\_table storage\_disk block\_device file\_map hash\_tree virtual\_storage data\_volume install\_check install\_file install\_disk phone\_image. docs/storage.md says what is checked. docs/install.md says how to run tools/install\_test.py, tools/install\_power.py and tools/entry\_test.py with a kernel of Android. docs/system-volume.md says how to start launchd from the system volume in QEMU, and docs/data-volume.md how to cut the power of its data volume. tools/switch\_test.py starts XNU from a file of Android.

### Development findings {#storage-findings}

- A jump from Android leaves the screen dark: the display driver of the vendor turns the panel off at a restart, before the module runs. The watchdog of the vendor stays on and the mark for a dump is cleared by then. This was read in the modules of the official package and not seen on a phone.
- The first start of iOS can stop for good on a fresh data volume. lsd registers the 220 apps and asks iconservicesagent for icons, which asks PosterBoard for colors. PosterBoard waits for SpringBoard, and SpringBoard waits for lsd. The stacks of the four processes were read over the debug port. tools/data\_volume.py --quick leaves out PosterBoard and the migration of data.
- With --quick launchd also leaves out 81 services for hardware, accounts and a network that the virtual board lacks, which took time from lsd. A volume of 3072 MiB made this way started in QEMU on 2027-01-02, and lsd had the whole list of apps, frameworks and extensions after 67 minutes.
- The machine of tests/phone\_board.py now has a stand-in for the secure firmware by default. tools/entry\_test.py asks for the one without it, whose command for QEMU is the same as before, and takes the node of the secure calls out of its device tree, because nobody answers smc there. The tool has not run again since this change.
- The first start takes over the link of the boot firmware and only wakes the device. After a failure the host and the device are reset and linked again from the highest gear down.
- Each logical unit answers its first command after a reset with a unit attention. Requests are repeated for that reason and for no other error.
- The queue has requests that write and that empty the cache of the device. It refuses them unless its owner allows writes, and a disk refuses them until it is unlocked. Only the storage of the virtual board does both, which tests/test\_storage\_disk.py checks for all of package.
- A device keeps what it confirmed only if the request asked for that or a flush came after it. If the device reports that it was reset while its cache may have had something, the queue closes, so that APFS cannot go on from a state that is not on the media.
- XNU refuses a container of APFS whose free queues have other limits than it computes from the size itself: min\(ceil\(ceil\(blocks / share\) / 71\), 512\) nodes, 3 in place of 2, with a share of 64, 32 or 16 blocks for containers below 2^18, below 2^20 and larger. iOS panics on a volume with the role of data that is not encrypted, so the volume of tools/data\_volume.py has no role.
- The flags 0x1 that APFS prints when it mounts a volume say that it is not encrypted, not that it is read-only. An earlier reading of them was wrong.
- A GUID partition table is taken only if both copies are whole and the same. Every range on the unit follows from it, so neither copy stands in for the other and a reading that is refused names the copy and the entry. Whether the tables of the phone pass, with the backup header in the last block and one identity for each partition, is not known before task S3.
- IOBlockStorageDevice completes a request exactly once: with a result other than success the caller does it, otherwise the device. Writes to a disk that is locked fail in MdrBlockDevice before the queue. Each partition is a device of its own, so a client cannot name a block outside of it.
- The map of a file carries the flags of FIEMAP, because an extent that was reserved and never written has a place on the disk and other bytes in it. F2FS of Linux 6.8 sets FIEMAP\_EXTENT\_MERGED for a pinned file, so that flag is accepted together with FIEMAP\_EXTENT\_LAST, and no other.
- F2FS reuses the blocks of a deleted or moved file only after it wrote a checkpoint \(set\_prefree\_as\_free\_segments in fs/f2fs/segment.c\), and both copies of the checkpoint are in the first MiB of the partition. That is why a digest of the first 32 MiB tells whether a map can still be right, also where the data is encrypted. Linux 6.8 in QEMU was stopped 330 times while it deleted a pinned file and wrote others: the head was unchanged in 272 samples and the blocks of the file were whole in all of them, and they were overwritten in 39 samples, all with a changed head. Mounting F2FS writable and unmounting it changed the head without any other write, and ext4 changed it while mounting.
- IOBlockStorageDevice is a class of an extension, so the kernel cannot link to it, and its symbols are not exported. package/iokit/MdrBlockDevice.cpp compiles the public IOBlockStorageDevice.cpp of IOStorageFamily 337.100.1 into the kernel and registers that class below the one of the extension after it was loaded. The class of V57AP has the same size, 144 bytes, and the same 190 entries of the virtual table with the same discriminators.
- The system images of the IPSW are not sealed: the volume of OS has the incompatible features 0x8 and that of SystemOS 0x28. Sealing happens during a restore. XNU mounts the volume read-only and then panics with "rootvp not authenticated after mounting".
- APFS goes on with an older checkpoint if the newest superblock of a volume is damaged, and mounts it. The log has one line about it, and tools/kernel\_boot.py takes that for a failure. APFS has checksums for its own structures only, so a changed block of a file is not found by the mount.
- QEMU 8.2.2 gives wrong answers to some UFS queries and the controller does not start. 10.0.13 works. For a unit that it does not have QEMU reports a failed target without sense data, which is no proof that there is no unit, so the virtual board reads unit 0 only.
- APFS has two pointers into AppleARMWatchdogTimer, for telling a watchdog when it changes the keys of a data volume. It skips that if kern.hv\_vmm\_present is set, as on the virtual board. The driver is for hardware of Apple and is left out. A phone is no virtual machine and needs a service instead before it uses a data volume.
- A pinned file of F2FS keeps its places across mounts, so its map can be written once. Android relies on the same: libfiemap of Android 17 records the extents of its images in /metadata and maps them at the next start. Only the witness has to be renewed before each switch.
- F2FS\_IOC\_SHUTDOWN with F2FS\_GOING\_DOWN\_FULLSYNC writes everything and stops F2FS, so the witness does not have to be taken after an unmount. init of Android 17 uses it when /data does not unmount. It also queues a write of the superblock with the reason, so the head has to be read until it is stable.
- A new map does not repair a file that was moved. dm-default-key encrypts by the place on the disk, so a move through it changes what lies on the medium below, where the other system wrote. Any difference from the map of the installation means that the disk in the file is damaged.
- A pinned file is allocated in whole sections, 2 MiB by default. In the worst case every section is an extent, so the limit of 65,536 extents in FileMap.h covers 128 GiB.
- On the first start after an update Android 17 mounts the data partition with checkpoint=disable until the update is committed. F2FS\_IOC\_SHUTDOWN then fails with EINVAL, and a restart loses everything written since. A switch has to wait until /proc/mounts shows /data without checkpoint=disable and the merge is done. The property vold.checkpoint\_committed does not tell that: vold sets it only after a commit that was needed, so an ordinary start never has it.
- For each section of a pinned file F2FS cleans up first if fewer sections would stay free than it keeps for itself and for reserved\_pin\_section. So \(free\_segments - 2 \* ovp\_segments\) of 2 MiB can be had without cleaning. More works too and takes longer.
- A program that hides root can change the properties of Android, so package/install takes the state of the lock and the slot from /proc/bootconfig. bootctl is only in debug builds of Android 17, so it asks IBootControl with the program service and compares the slot of both.
- After F2FS\_IOC\_SHUTDOWN the calls that F2FS handles itself fail with EIO, but FS\_IOC\_FIEMAP still works. So the places are compared once more after the data partition has stopped, with the file open all the time.
- F2FS cleans no section whose blocks are all in use \(gc\_data\_segment in fs/f2fs/gc.c\), so a whole file is not moved even while it is not pinned. Writing to it through the file system does move it.
- A new file can have the places of a deleted one, so the map alone does not tell them apart. The file carries the digest of its map, its inode number and its generation in an extended attribute.
- Without a recovery partition the public boot program of Qualcomm \(abl/tianocore/edk2 at 2359bbec15c5\) starts recovery with the boot partition of Android. So madrid has no partition that could start another system without being in the way of Android. The boot program of the phone may differ.
- gki\_defconfig of android17-6.18 does not set CONFIG\_KEXEC, so Android cannot start the other kernel directly.
- The images of an IPSW have no seal, so XNU refuses them with rootvp not authenticated. The three functions native\_verified\_block\_\* that UniXNU's offline-owner patches call are in package/iokit/MdrBlockDevice.cpp now. They say yes only for a volume whose device compares every block with a tree of SHA-256 digests. The root of the tree is a property of /chosen and never read from the disk. After the first block that differs the disk stays closed, so that APFS cannot go back to an older checkpoint.
- The map of a file and the pass of a switch are two records \(task S5.3\). The map is written once and names the end of the last checkpoint, which has to be within the 32 MiB of the witness. The pass has the digest of the map and the witness of now. It cannot say that the file is still in its places: the other system has to compare the file with the map before it writes a pass, or the pass holds and the blocks are of another file.
- The boot program of OS4.0.37.0.XEOCNXM marks the slot as unbootable after an image that cannot be loaded, like the public source of Qualcomm. A start from a running Android has no such effect.
- Android hands the pass and, 4 KiB later, the map to UniXNU in memory. Nothing on the flash says that iOS comes next, so after a loss of power or a crash Android starts. mdr\_record\_open in package/links/FileMap.c checks both.
- Android mounts F2FS with fsync\_mode=nobarrier, so fsync can return before the data is on the flash. syncfs writes a checkpoint with a flush. package/install uses it for the file and for its map.
- Each step of an installation ends with one small piece that is written alone after a flush: the map, the header of the partition table in the file, and the pass. Without it the next step does not begin, so a command that was interrupted is given again from its start.
- The common kernel of Android has no kexec, but a module may register the last handler of a restart. package/install/module keeps an image in memory, turns the other processors off with remove\_cpu, and at the end copies it into place and jumps with the MMU and the caches off. All functions that it needs are exported by the certified kernel android17-6.18 \(build 15694792\), and none of them reads or writes a file or a disk.
- The module only acts when every byte was loaded, the restart has the command unixnu and one processor is left. An image that lacks a byte, another command, none, a crash of the kernel or a processor that stays on lead to the ordinary restart.
- With the protected KVM of Android a part of the kernel image goes on working in EL2 after the jump. When the image of UniXNU was written over it, the next processor could not be turned on any more.
- The kernel refuses a module whose struct module has another size. So the module needs the options of the kernel that it is for, also those for BTF, which are off without pahole.
- If Android has written nothing since the pass was made, the pass stays good. That is right, as no block was used again.
- Only package/install writes to a unit of a phone, and only to one partition that it unlocked. It goes through the device of that partition, so the kernel of Android refuses what lies outside, too. Nothing in the kernel for iOS does.
- The place of the record of Android is fixed when the image is made: 13 MiB in front of the device tree. The record of the image and /chosen/mdr-record of the tree of XNU both name it. A kernel whose tree has that property uses the file of Android or restarts, and never another disk.
- No driver owned PE\_halt\_restart, so XNU stopped instead of restarting or turning off. package/iokit/Restart.cpp does it with PSCI, by the instruction that /psci of the device tree names. UniXNU writes /psci only for more than one CPU, so tools/kernel\_boot.py adds it for the virtual board.
- PEHaltRestart first waits until the power management is quiet. When the storage is refused, early in the start, that never happened in QEMU, and XNU panicked after 30 seconds with Halt/Restart Timed Out. Nothing is mounted then, so package/iokit/Record.cpp calls haltRestart of the platform directly.
- A disk inside a disk shares the extents of the outer one. mdr\_disk\_part cuts a partition out of the file, so a block of iOS goes through two checks, its partition and the map.
- The virtual display writes that it was published too, so tools/switch\_test.py looks for the line of MdrVirtualStorage. Two macOS runs of 2027-01-02 failed in I1.8 because a test of each kind was merged with the other: no disk had been published.

### Completion criteria {#storage-completion}

- Capacity and GPT of a phone match the values that Android reports, the system volume mounts, and writes are tested on disposable media first.

### Current limits {#storage-limits}

- Tested on simulated hardware. The block device has mounted a system volume in QEMU, from the controller of QEMU and not that of a phone. What authenticates the volume is a tree of digests of this port and not the seal of Apple, which the images of an IPSW lack. launchd goes through its boot tasks with a data volume and starts services. With a virtual display SpringBoard keeps running, and with a list of all apps it goes on to open the setup assistant. The others keep running, but whether they do their work was not checked. The data volume is not encrypted. Writes were tested on a virtual disk only, and the losses of power follow the rules of SCSI and not those of a real flash. The program of package/install ran in QEMU only, not on a phone and not built with the NDK, and its limits for the battery, the reserve and the sizes are first values. Only the storage of the virtual board starts from a file of Android, with a record that the test made. The digests in the record are no signature.
- madrid has no recovery partition \(read on a phone on 2027-01-02, OS4.0.37.0.XEOCNXM\), so iOS starts from a running Android through package/install/module. That ran in QEMU only. QEMU has no caches, no watchdog, none of the small processors of the phone and not its hypervisor. So the cache maintenance of the module, what Linux leaves of the hardware, and whether the hypervisor lets the jump pass are open.
- What F2FS does was seen in a virtual machine with x86\_64 and not on a phone. The loss of the cache of the flash follows a model in which each unit has its own. The power went at some of the requests of each command in the virtual machine, and at every write only in the tests without a file system. What the boot program does with slots and recovery was read in public sources and not run. Only the mark after an image that cannot be loaded was also read in the one of OS4.0.37.0.XEOCNXM.

### Next action {#storage-next_action}

- Read the partition names and the format of the data partition on a phone \(task S3\). The witness of a map needs one vbmeta\_a and one vbmeta\_b.
- Find out whether a restart that iOS asks for gets through once the services run. So early in the start that refuses a file PEHaltRestart waits for the power management without end.
- Let something feed the watchdog before iOS runs for longer than the time in the image.
- Read item 30 of docs/phone-tasks.md, which says whether a phone can start UniXNU from Android.
- Check whether the services that launchd starts do their work \(part of task S6\).

### Evidence {#storage-evidence}

- `host`: [With --quick the volume holds the two settings with the owner and the modes that iOS expects, and what was there stays.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_data_volume.py)
  Command: <code>python3 tools/check.py data_volume</code>. Revision: `566b4744d1ad8ca1b54571abf0f1e32a40eaad44`.
- `host`: [Local run on Linux without a linked log, with QEMU 8.2.2 and the kernel of boot.img in the official package OS4.0.37.0.XEOCNXM \(6.18.21-android17-5-gc3cd730ba182\), which is the one of the phone. The module was built for build 15694792 of Google as before. All 11 cases passed. The 636 modules in the package use 4089 symbols that this build exports, and no checksum differs. No driver of the vendor and no hypervisor of the phone took part.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/entry_test.py)
  Command: <code>python3 tools/entry_test.py KERNEL --firmware build/uefi/MADRID_PHONE.fd</code>. Revision: `45538590d03f114eae20afb0c11c85cd72722db2`.
- `host`: [Local run on Linux without a linked log, with QEMU 10.0.13 and the same kernel of Google. All 11 cases passed with the firmware that turns the watchdog on, keeps the record of Android and has a kernel that asks for it.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/entry_test.py)
  Command: <code>python3 tools/entry_test.py KERNEL --firmware build/uefi/MADRID_PHONE.fd</code>. Revision: `229af7aa089f7b401040db9896974bba8b351776`.
- `host`: [Local run on Linux without a linked log, QEMU 10.0.13, 49 seconds. XNU, prelinked, SHA-256 ded75ec87f04c40149f2886de017ba9b849f98138fbc78c1c23b02b5689000ff, started on a machine with the addresses of the phone from a file of 512 MiB in 540 pieces in any order. It mounted two authenticated system volumes and the data volume and ran the data test for 10 rounds. All 394 requests were to blocks of the data volume in the file, and our own reader found every file through the map afterwards. Without a pass of this start, after one byte of Android changed, with a wrong bit in the map, with the pass of another map and without a partition table in the file XNU named the reason, published no disk, wrote nothing and restarted. The system volumes are made up and have no launchd.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/switch_test.py)
  Command: <code>python3 tools/switch_test.py KERNEL --report REPORT --folder FOLDER</code>. Revision: `229af7aa089f7b401040db9896974bba8b351776`.
- `host`: [tools/switch\_test.py on macos-26-intel at 427ea5c with the kernel of that run, SHA-256 e8f306fbb38b70997236e2f9778c35b8b1a9671d05908834408a942703d11de6. All 6 cases passed: 394 requests, all in the data volume, and nothing written and a restart with no, a stale, a damaged and a foreign record and without a partition table.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53300985777/job/165069723173)
  Command: <code>python3 tools/switch_test.py KERNEL --report REPORT --firmware MADRID_PHONE.fd</code>. Revision: `427ea5c8ae438676359d7e76558c5f2be0090f48`.
- `host`: [Local run on Linux without a linked log, with QEMU 8.2.2 and the certified common kernel android17-6.18-2026-06 \(build 15694792, 6.18.21, arm64\) as Google released it. All 11 cases passed. The module refused 14 bad images. It started a made-up program of 64 MiB, one part of it in the place of the kernel of Android, from EL1 and from EL2, and every byte, the registers and the caches were as expected and a second processor could be turned on. The same passed with protected KVM when the place of the kernel was left alone. The firmware of a phone with a made-up kernel in its payload ran up to that kernel. A missing byte, an image that was let go, no image, another command, none, a crash of the kernel and a processor that stays on all ended in the ordinary restart.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/entry_test.py)
  Command: <code>python3 tools/entry_test.py KERNEL --firmware build/uefi/MADRID_PHONE.fd</code>. Revision: `8d05eaf87db6051f477759b0e2b5c902f1590d66`.
- `host`: [Local run on Linux without a linked log, with QEMU 8.2.2, f2fs-tools 1.16.0 and the common kernel android17-6.18 at 76049d83755a for x86\_64 with tests/install\_kernel.config. An installation with a file of 64 GiB and its removal wrote one block of the header into the file and 1,036 blocks of a disk that has nothing of Apple. A switch wrote 2 blocks, both from F2FS. Nothing was written to a partition other than the one for data, and afterwards all others were byte by byte as before. The power went 27 times during the four commands, 8 of them in create, 8 in write, 6 in switch and 5 in remove, in four runs with the seeds 5 and 6. Each time Android had its files, and the command was given again and did its work. After a switch iOS opened the whole disk, and its pass was refused once Android had written. When the flash refused writes, or the module refused the record after the data partition was stopped, nothing was lost and the next call did its work. fsck.f2fs found nothing. A file stood in for the module.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/install_power.py)
  Command: <code>python3 tools/install_power.py bzImage --folder FOLDER --cuts 4 --seed 5</code>. Revision: `8d05eaf87db6051f477759b0e2b5c902f1590d66`.
- `host`: [The same machine and kernel, with a file for the module. The phone went through an installation, two switches and a removal. Every state of the phone that does not allow a switch was made once and refused. The image, the device tree and the map that were handed over were byte by byte as expected, and mdr\_record\_open opened the disk with them. 2,047 blocks written there by the side of iOS were the same after Android had written, deleted and cleaned. The pass of before was refused and a new one opened the disk. No partition other than the one for data was changed. getprop, service, the battery and the state of the update were stand-ins.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/install_test.py)
  Command: <code>python3 tools/install_test.py bzImage --folder FOLDER --files 20</code>. Revision: `8d05eaf87db6051f477759b0e2b5c902f1590d66`.
- `host`: [mdr\_record\_open takes a pass and a map from memory. A record that is too short, damaged, or whose map does not belong to the pass or to the disk is refused.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_file_map.py)
  Command: <code>python3 tools/check.py file_map</code>. Revision: `8d05eaf87db6051f477759b0e2b5c902f1590d66`.
- `host`: [A disk that tools/install\_disk.py made is written into a file of two pieces, with the power going at every write. It is whole or counts as not finished, and nothing outside of the file changes. Damaged contents and those for a disk of another size are refused.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_install_disk.py)
  Command: <code>python3 tools/check.py install_disk</code>. Revision: `3eb242d57417373e9d2c3ca33f0dcaa400b19ca2`.
- `host`: [Local run on Linux without a linked log, with QEMU 8.2.2, f2fs-tools 1.16.0 and the common kernel android17-6.18 at 76049d83755a for x86\_64 with tests/install\_kernel.config. mdr-install made a pinned file of 64 GiB in 1,004 pieces on F2FS over dm-default-key, on a made-up phone of 256 GB. links/FileMap.c opened it with the map and the pass. 5,978 blocks written at its places were there after Android had started, written, deleted and cleaned, and the files of Android were unchanged. The pass of before was refused. An update in each of its states, another slot, a command for recovery, and a file that was let loose, moved, deleted, replaced or not finished stopped the tool, and the map stayed as it was. getprop, service, the battery and the state of the update were stand-ins.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/install_test.py)
  Command: <code>python3 tools/install_test.py bzImage --folder FOLDER --files 20</code>. Revision: `3a9b15631a23f1738efebd5307d8e63c45c4929c`.
- `host`: [The maps and passes of package/install are byte by byte those that the test writes from docs/storage.md, however the file system cuts the pieces. In a made-up root of a phone each of 46 changes alters only the facts that depend on it, and mdr\_install\_check refuses the phone.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_install_file.py)
  Command: <code>python3 tools/check.py install_file</code>. Revision: `3a9b15631a23f1738efebd5307d8e63c45c4929c`.
- `host`: [Made-up phones of 256 GB, 512 GB and 1 TB with either slot pass. Each fact that is wrong or was not read is refused by its own name, also a reserve that lacks one byte, a partition that is missing, there twice or of another size than its pair, a damaged table and a unit that does not answer. 300 random states give the sizes that a second formula in Python gives.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_install_check.py)
  Command: <code>python3 tools/check.py install_check</code>. Revision: `0c25c989309178f439f5340a3695e4c93c27b626`.
- `host`: [QEMU with the Android common kernel android17-6.18. On a used F2FS of 6 GiB a pinned file of the 5,708 MiB that need no cleaning was made without any. On one of 4 GiB with every second MiB of the used part free, a file of 1,486 MiB, all but the reserve, was made in 9.0 seconds after F2FS had moved 172,778 blocks, and in 1.4 seconds when it was cleaned before. The programs of this test are not in the repository.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/install.md)
  Command: <code>One-off run, described in docs/install.md</code>. Revision: `0c25c989309178f439f5340a3695e4c93c27b626`.
- `host`: [Local run on Linux without a linked log, with QEMU 10.0.13, the prelinked kernel 0ca3f44aa0f9076928cb70586c132368206554aa13ba58f87fcecfd03a61682b, the images of iOS 27.0.1 24A446 for V57AP and a data volume of 1 GiB with the folder keybags. launchd started 52 different services by its own log and ran for 420 seconds more. usermanagerd started once and did not abort, and no service was killed. Four services ended: SpringBoard three times with SIGTRAP, watchdogd and mtmergeprops with 0 and iomfb\_fdr\_loader with 1. In another run the debug port of QEMU showed why SpringBoard ends: FBSDisplayMonitor.m wants more than no display, and the virtual board has none. Whether the others work was not checked. tools/data\_test.py with 100 losses and one restart passed with this kernel, too.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/system-volume.md)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --firmware MADRID_QEMU.fd --disk DISK --root UUID --roots ROOTS --trust-cache BUNDLE --data DATA --settle 420</code>. Revision: `babcb7fbc7fbe78697ec99caa917348bd11093a4`.
- `host`: [S4.1, S4 and S5 pass at a8589eb on GitHub's macOS 26 with an Intel processor, with made-up system volumes and so without launchd. The kernel linked there wrote 8,551 requests, none outside of the volume or the block of the mark. 300 losses of power took nothing that was confirmed, and 247 of them did when the disk ignored flushes. Three starts from such disks found everything.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53259108408/job/164933785819)
  Command: <code>.github/workflows/iokit.yml</code>. Revision: `a8589eb6405bfb5fbe0b0a53e8807190a722fe93`.
- `host`: [Local run on Linux without a linked log, with QEMU 10.0.13, the prelinked kernel 51d9e954090abaaceb92c4984ccd5757015eec848cd247e7500c4ce0c3dfe14e and the images of iOS 27.0.1 24A446 for V57AP. The original launchd finished the early boot and started 53 different services by its own log, SpringBoard among them. For 300 seconds neither launchd ended nor the kernel panicked. usermanagerd aborted 11 times because it found no manifest of personas, and others ended with SIGKILL. Whether any service works was not checked. Before the patch the same start ended with SIGABRT of launchd. tools/data\_test.py with 100 losses and one restart passed with this kernel, too: nothing that was confirmed was missing, and launchd started its first service from the disk after a loss of power and from a full one.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/system-volume.md)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --firmware MADRID_QEMU.fd --disk DISK --root UUID --roots ROOTS --trust-cache BUNDLE --data DATA --settle 300</code>. Revision: `d94a57f6607f0f51b510995c26861c6f827aa930`.
- `host`: [S5 at 0532e34 on GitHub's macOS 26 with an Intel processor, with made-up system volumes and so without launchd. fsck\_apfs and macOS accept the volumes of tools/apfs.py. The kernel linked there wrote 8,523 requests, none outside of the volume or the block of the mark, and went on after the volume was full. 300 losses of power took nothing that was confirmed, and 246 of them did when the disk ignored flushes. Three starts from such disks found everything. S4.1 and S4 pass in the same run. The job on Apple silicon got no runner.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53247145022/job/164895861580)
  Command: <code>.github/workflows/iokit.yml</code>. Revision: `0532e34a99f7f7fce3d2acab41355818e347de12`.
- `host`: [Local run on Linux without a linked log, with QEMU 10.0.13, the prelinked kernel e1d0c3b7cb7eb803184f98e7c54c066cfa0ffbffec00cdf33b34ea5cb643e34a and the images of iOS 27.0.1 24A446 for V57AP. XNU wrote 8,572 requests with 124 MiB and 133 flushes to a data volume of 128 MiB, none of them outside of the volume or the block of the mark, also when the volume was full. 1,000 made-up losses of power took nothing that was confirmed. With a disk that ignores flushes 800 of them took something and were noticed. XNU started from 10 of these disks, found everything and went on, and 1,000 more losses there took nothing. The original launchd went through its boot tasks from the last disk, and again with a full volume, whose space was free afterwards. With made-up system volumes and 300 losses the result was the same.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/data-volume.md)
  Command: <code>python3 tools/data_test.py KERNEL --report REPORT --firmware MADRID_QEMU.fd --disk DISK --root UUID --roots ROOTS --trust-cache BUNDLE --folder OUT --losses 1000 --starts 10</code>. Revision: `c442d076de88e6a6e3818e543f141573a6761a4b`.
- `host`: [The test of the kernel runs on a made-up file system whose power goes at each of its calls, and nothing that was marked is missing. If that file system forgets what it confirmed, or any file is changed, the test notices. The states that tools/data\_test.py makes from a log are all that the rules allow and no other. Disks are locked until their owner and the owner of the queue allow writes, and nothing of package unlocks one for the phone. fsck\_apfs of macOS 26 found nothing wrong with volumes of tools/apfs.py, and macOS read the contents, modes, times and attributes of 3,000 files as they were written.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_data_volume.py)
  Command: <code>python3 tools/check.py data_volume storage_queue storage_disk block_device</code>. Revision: `c442d076de88e6a6e3818e543f141573a6761a4b`.
- `host`: [S4 at 32ae119 on GitHub's macOS 26 with an Intel processor: the kernel linked there mounts a made-up volume of newfs\_apfs, authenticates it against its tree of digests, and misses SystemOS, as expected without the images of Apple. A changed byte in the first block is reported with its number. K2 to K5 pass in the same run. The job on Apple silicon got no runner.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53239154791/job/164870106094)
  Command: <code>.github/workflows/iokit.yml</code>. Revision: `32ae1198279aa922f1cd48af35901e5d77b7773d`.
- `host`: [The map stays and only the pass is made again after the other system wrote, and both open the file. A pass of before, one of another map, one cut off at any byte or with the rest of the one before it, and every damaged byte are refused. So is a map whose last checkpoint ends behind the first 32 MiB. A made-up file of 524,288 pieces, none next to another, reads back piece by piece. mkfs.f2fs 1.16.0 ends the last checkpoint at 6 MiB for partitions from 64 MiB to 4 TiB.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_file_map.py)
  Command: <code>python3 tools/check.py file_map</code>. Revision: `b109bc07b3772d501813da633184eadf51ac0634`.
- `host`: [S4.1 on macOS 26 with Intel. The prelinked kernel c2d31953 mounted a volume that newfs\_apfs had made, as its root and read-only, from the UFS of QEMU 10.0.13. Then it stopped because the volume is not authenticated. With one changed byte in the partition table it published no disk and had no root device.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53234324064/job/164854577132)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --firmware MADRID_QEMU.fd --disk DISK --root UUID --settle 90</code>. Revision: `c29d0c2d0bb46f2f57125fdcebb6e8f0bc98cfef`.
- `host`: [Trees that tools/system\_disk.py made read back through links/HashTree.c for disks with one to three levels. Every kind of change, in the data, in any level or in the root, two blocks that changed places, trees of another size and failed reads are refused, and nothing of a changed block gets out. In the simulated IOKit the three answers for XNU agree: yes only for a single volume with this number or UUID on a device with a tree that has matched so far.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_hash_tree.py)
  Command: <code>python3 tools/check.py hash_tree block_device virtual_storage</code>. Revision: `c29ada09c18c7ff5c09ee08bccd30590908a076a`.
- `host`: [Local run on Linux without a linked log, with QEMU 10.0.13 and the prelinked kernel 5a2fb5fd of docs/linux-kernel.md. The disk has both images of iOS 27.0.1 24A446 for V57AP and their trees. XNU authenticated and mounted Rave24A446.V57OS and Rave24A446.V57SystemCryptex read-only and started the original /sbin/launchd, Darwin Bootstrapper Version 7.0.0. It ran 23 boot tasks and ended with tzinit, which exited with EROFS because there is no data volume. One changed byte in the superblock of the volume, in the dyld cache or in a digest, and another root for SystemOS each closed the disk before the block was used. Without the root of SystemOS its mount was refused, without both the root volume was, and without the trust caches launchd was killed.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/system-volume.md)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --firmware MADRID_QEMU.fd --disk DISK --root UUID --roots ROOTS --trust-cache BUNDLE</code>. Revision: `c29ada09c18c7ff5c09ee08bccd30590908a076a`.
- `host`: [The same kernel and tools, dm-default-key and a pinned file of 1 GiB. Mounted with checkpoint=disable, as after an update, files were written and deleted and a pinned file of 534 MiB was made before a cut. Afterwards the new files were gone, the deleted one was back, and the file of iOS had its places and its 16,384 sampled blocks. A pinned file larger than the free space was refused. F2FS\_IOC\_SHUTDOWN failed in that state and the last file written was lost. After a commit it worked and the file stayed. The programs of this test are not in the repository.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/install.md)
  Command: <code>One-off run, described in docs/install.md</code>. Revision: `b689a6bec1502771bb7a30b2e76e33a0c733177c`.
- `host`: [VirtualStorage.cpp and VirtualUfs.c run against a made-up controller. Damaged tables, failed reads, a unit without sense data and a controller that does not start publish nothing. The judge of tools/kernel\_boot.py refuses a log that lacks one of the five steps of a mount, has them in another order or for another volume, or reports a damage.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_virtual_storage.py)
  Command: <code>python3 tools/check.py virtual_storage kernel_boot block_device</code>. Revision: `7bf106106bc1f6d432fcb90efaa3a3d09bdb2d45`.
- `host`: [Local run on Linux without a linked log, with QEMU 10.0.13 and the kernel c3571037 of docs/linux-kernel.md. Disk of the two unsealed images of iOS 27.0.1 24A446 for V57AP, 2525696 and 1503232 blocks of 4096 bytes. XNU published both, chose the volume Rave24A446.V57OS by its UUID, mounted it with the flags 0x1 and stopped with rootvp not authenticated after mounting. With one changed byte in the partition table nothing was published, with one in the superblock of the container or another UUID there was no root device, and with one in the newest superblock of the volume the run failed because APFS reported the damage.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/system-volume.md)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --firmware MADRID_QEMU.fd --disk DISK --root UUID</code>. Revision: `7bf106106bc1f6d432fcb90efaa3a3d09bdb2d45`.
- `host`: [QEMU with the Android common kernel android17-6.18 at 76049d83755a \(6.18.39, x86\_64\) and f2fs-tools 1.16.0. A pinned file of 512 GiB on an empty disk of 1,000 GiB had 38 extents, and one of 5 GiB with every second section free had 2,560. Below dm-default-key a pinned file of 1 GiB kept its places and its 16,384 sampled blocks while the disk was filled to 98 percent, cleaned and cut off five times. A file that was not pinned was moved, and all 192 sampled blocks were wrong through a fresh map. After F2FS\_IOC\_SHUTDOWN the first 32 MiB stayed the same through more writes, unmounting, a restart, fsck.f2fs and a read-only mount, and changed after a writable mount and unmount. The programs of this test are not in the repository.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/install.md)
  Command: <code>One-off run, described in docs/install.md</code>. Revision: `1c6614ae2b45cb4845b14f79265eab6219b77b5c`.
- `host`: [A file in an ext4 image of e2fsprogs 1.47.0 is deleted, another takes its blocks and more follow. The old map is refused after each step, and without its witness it would have read the other file. A changed byte anywhere in the witness, a changed or swapped vbmeta, a partition that is missing or there twice and each failed read are refused as well. 25 more deliberate faults each made a test fail.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_file_map.py)
  Command: <code>python3 tools/check.py file_map</code>. Revision: `cd927bb841368bd293d9ec28b095113714ecd910`.
- `host`: [A file of 5 MiB in more than 300 pieces, written into an ext4 image with debugfs of e2fsprogs 1.47.0, reads back byte for byte through the places that debugfs reports. Its sparse files and files with reserved blocks are refused. 300 files cut at random and one of 65,536 pieces read back too, and one more block for any piece is refused. So are holes, shared blocks, ranges outside, every flag but LAST and MERGED, every damaged byte, another table and a restarted link. SHA-256 agrees with hashlib. 52 deliberate faults each made a test fail or never end. Three others change no result.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_file_map.py)
  Command: <code>python3 tools/check.py file_map</code>. Revision: `833146fc0fc935a596ba02170114357a27ec28df`.
- `host`: [The class runs with the real disk, table and queue code between made-up units and a simulated IOKit. Four partitions of two units read back block by block and whole, also from several threads at once. Writes and ranges outside reach no request, a closed device and a restarted link give no media, and each step of registration and opening is undone after a fault. The completion is called exactly once and outside of the gate. With test\_storage\_disk.py, 53 deliberate faults each made a test fail. A 54th did not, as it only ends a search early and the result stays the same.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_block_device.py)
  Command: <code>python3 tools/check.py storage_disk block_device</code>. Revision: `7e3cd4a22c7f16ec173ff65763c322daebdd27dd`.
- `host`: [Made-up units with seven sizes of blocks and entries give their partitions back. Every changed byte of a header or list, wrong values with right checksums, copies that differ, units cut short, overlaps, ranges outside and each failed request are refused, with the copy and the entry. A table of sfdisk from util-linux 2.39 reads the same. 37 deliberate faults in the reader each made a test fail.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_partition_table.py)
  Command: <code>python3 tools/check.py partition_table</code>. Revision: `7327b3c58864301e8c5b96b68c3c73dfe0296941`.
- `host`: [Requests match the formats of UFS and SCSI byte by byte, and no damaged answer passes as data.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/storage_queue.cpp)
  Command: <code>python3 tools/check.py storage_queue</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.
- `host`: [Takeover, cold start, gear selection and stop recover from a fault at every step.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/links.cpp)
  Command: <code>python3 tools/check.py links</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## Display {#display}

`host-verified`

Components: `GopFramebuffer`, `MdrFramebuffer`, `MdrVirtualDisplay`.

### Hardware and dependencies {#display-inputs}

- A main screen with 1208 by 2624 pixels and a rear screen with 596 by 976 pixels, both on DSI, and the framebuffer of the boot loader.

### Configuration {#display-configuration}

- GopFramebuffer is selected. The supplies of both panels are blocks of package/power/Supply.c. MDR\_PANELS in package/board/BoardData.inc has the link, the timing and the rates of both, from the panel nodes of the stock tree.

### Procedure {#display-procedure}

- Run python3 tools/check.py display framebuffer board. docs/virtual-display.md says how to compare the table of the display class with the files of Apple and how to start iOS with a screen in QEMU.
- Follow tasks D1 to D4 in docs/roadmap.md.

### Development findings {#display-findings}

- iOS opens only a display of Apple's class IOMobileFramebufferLegacy, so MdrFramebuffer is a subclass of it. The class has 379 slots and no public source. package/iokit/abi has the slots of V57AP, and tools/framebuffer\_target.py compares them with the component and the linked kernel.
- The slots 214, 216, 257 and 258 are called with the number that the superclass declares and not with the one in the table of the class itself.
- The kernel is built with -mkernel, so even a qualified call of a superclass goes through its vtable, which the linked kernel lacks. MdrFramebuffer calls it over C functions whose addresses the prelink fills in.
- IOMobileFramebuffer.framework counts the nodes below /arm-io with the device\_type display-subsystem. Without one it looks for no display and SpringBoard aborts, even though the driver runs.
- lsd answers SpringBoard only after it has scanned all apps, frameworks and extensions, so the wait in LSApplicationRecord ends by itself. SpringBoard then opens Setup and aborts when its scene is taken away. The time limits of iOS are the suspected reason, as the virtual board is much slower than an iPhone.
- The supply table ends with both panels in reset. Their start sequence and DSI are missing.
- The vendor's display driver also sets GPIO 9 of PMIC 3, which supplies the rear touch controller. Both must not change it against each other.
- The five modes of each panel differ only in their rate, so a change of the rate never resizes a frame. The sixth mode of the main panel has a variable frame time and is not in the table.
- Both panels keep the picture themselves and take compressed frames of one byte for each pixel. At 120 Hz the main panel needs 5.3 of the 7.3 ms that the stock tree allows for a frame, and the rear one 3.7 ms.
- The stock tree has no driver that programs the DPU, DSI, their PHY or the display clocks from the application processor. All of them are behind the firmware of the display coprocessor, which the boot loader starts before the kernel.
- kits/ArtDisplay of the SoC repository sends that firmware its messages since 9630899. It needs the commands of each panel at run time. They belong to the vendor and are not in this repository.

### Completion criteria {#display-completion}

- The framebuffer of the boot loader shows the kernel log, then both panels start without it at every refresh rate.

### Current limits {#display-limits}

- The modes, the frames and the messages to the display coprocessor are checked in simulation. The kit is not connected with MDR\_PANELS and the supplies, nothing sent a frame to hardware, and no display service of iOS uses this code yet. The screen of the virtual board is another one: iOS opens it and SpringBoard no longer aborts for lack of a display, but no picture of iOS has reached it. Swaps were tested with made-up requests only.

### Next action {#display-next_action}

- Keep the framebuffer of the boot loader for the first boot, then drive the panels through the display coprocessor: give ArtDisplay the panels and the supplies, and read the numbers of the screens and layers on a phone \(D1\).

### Evidence {#display-evidence}

- `host`: [K2 to K5, S4.1, S5 and S4 passed on macOS with the display class in the kernel. K3 compared all 379 slots and 220 thunks. The last step \(L0\) failed because the QEMU of that machine has no command for a picture of the screen, which tools/stop\_test.py no longer needs.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53296668235/job/165052944829)
  Command: <code>.github/workflows/iokit.yml</code>. Revision: `566b4744d1ad8ca1b54571abf0f1e32a40eaad44`.
- `host`: [Made-up requests for a picture are accepted or refused as docs/virtual-display.md says, and rows are copied within both memories only. Damaged tables, thunks and signature numbers are found.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_framebuffer.py)
  Command: <code>python3 tools/check.py framebuffer</code>. Revision: `566b4744d1ad8ca1b54571abf0f1e32a40eaad44`.
- `host`: [Local run on Linux without a linked log. All 379 slots, signature numbers and addresses of the table agree with IOMobileGraphicsFamily of V57AP, and so do the 220 thunks and the 379 slots of MdrFramebuffer in the linked kernel.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/framebuffer_target.py)
  Command: <code>python3 tools/framebuffer_target.py --apple APPLE --work WORK</code>. Revision: `566b4744d1ad8ca1b54571abf0f1e32a40eaad44`.
- `host`: [Local run on Linux without a linked log, in QEMU 10.0.13 with the system volume of iOS 27.0.1 24A446 for V57AP. The driver published 1024 by 768, backboardd opened the display, and SpringBoard kept running for an hour without a panic. It then still waited for the list of apps that lsd builds, and no swap had arrived. A later run with a new volume of --quick finished the list after 67 minutes. SpringBoard got to its main loop and opened Setup, whose scene was taken away, and aborted on an assertion. With a counter ten times slower, in a changed QEMU, both kept running for four minutes. No swap arrived.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/virtual-display.md)
  Command: <code>python3 tools/kernel_boot.py KERNEL --report REPORT --disk SYSTEM --root UUID --roots ROOTS --trust-cache TRUST --data DATA --memory 4096 --cpus 3</code>. Revision: `566b4744d1ad8ca1b54571abf0f1e32a40eaad44`.
- `host`: [The modes agree with the device tree. Two simulated panels read whole frames from one memory at their own times. Frames with a wrong size, line length or range, memory of the other screen and tickets of the other screen are refused, and a screen that stops answering changes nothing on the other one.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_display.py)
  Command: <code>python3 tools/check.py display board</code>. Revision: `0b074550302d8cf9ff10a38b63d92d7b0e975ddd`.

## Input {#input}

`host-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Goodix GT9926 on the main screen and GT9615 on the rear screen, each on a serial engine with SPI firmware.

### Configuration {#input-configuration}

- The peripherals node is disabled. Each touch node also needs xiaomi,confirmed-capture with the mailbox address, the rotation and the sensor number read on a phone.

### Procedure {#input-procedure}

- Run python3 tools/check.py touch touch\_protocol touch\_replay touch\_capture digitizer hid\_bindings hid\_target. Follow docs/hid-target.md with a local kernel and the matching Apple files for K3.

### Development findings {#input-findings}

- The Goodix chip clears only the status byte once a frame was taken, so reading again without a new one finds a wrong checksum and restarts the controller. TouchService therefore reads only when the pin asks for it. If the line is given up, the last interrupt may have taken the latch along, so mdr\_touch\_power\_waiting looks at the level of the pin instead. That the pin stays low until the frame was taken is an assumption until T2.1.
- tools/hid\_bindings.py and tools/hid\_target.py share their reader of slots and thunks with the tools for the display class.
- The hypervisor of the stock release does not allow FIFO on both SPI engines. The driver then uses the DMA of the serial engine with a table that maps four pages.
- SPI has to be ready before the reset is released, so that chip select stays idle while the controller starts.
- IOHIDDevice::start publishes the service itself. Each screen has its own work loop, location ID and report buffer. A refused frame keeps its timestamp. Once a release is accepted, a failed termination can be retried without reporting the release twice.
- The host test links all 51 thunks with a synthetic slide symbol using ld64.lld. It reads the relocated loads and targets and rejects a damaged instruction.
- tools/hid\_bindings.py takes only a kernel with the CPU subtype 0xc0000002, the ABI of the kernel. Its made-up kernel has the same value.
- The 51 addresses are 0x1f000000000 above Apple's fileset on purpose. UniXNU links XNU at 0xfffffff007004000, rebase\_collection moves the whole fileset there, and XNU takes vm\_kernel\_slide from that base. The table was correct and did not change.
- The step that registers the class of the digitizer late is late\_class in tools/hid\_bindings.py now, and the block device uses it as well. The object of the digitizer did not change.
- The V57AP fileset has no symbols. IOHIDDevice is found by the name and size that it registers. The pointers in its 207 slots carry the discriminators of the declarations in the public headers, in the same order. That proves 49 methods. The constructor and the destructor follow from the calls of both derived classes in the component. Two slots share a discriminator, so the position counts too.
- The stock driver switches raw frames with the command 0x90 and coordinates with 0x91, always one on and the other off, and libtouchreport of Android computes the contacts from raw frames. So coordinates from Android say nothing about the edges or the rotation of the controller. This driver sends neither command yet.
- The firmware files of OS4.0.37.0.XEOCNXM have the versions 05 80 ff 46 and 05 80 03 27. A phone reported the same on 2027-01-02 and dts/madrid.dts asks for them since 79e5645. mdr\_goodix\_identify takes no other, so an update of the stock system may need new values. While the rear screen is off in Android, its controller runs a program for gestures instead, with the product GEST and the version 00 01 01 04, and the driver refuses it.

### Completion criteria {#input-completion}

- Ten fingers on both screens reach iOS with the right position, and a restart of a controller goes unnoticed.

### Current limits {#input-limits}

- The digitizer was exercised with simulated SPI and IOKit. The 51 addresses are specific to V57AP 24A446. Delivery of contacts to iOS has not been observed. The interrupts of the pins were simulated, and no event source was triggered in a running XNU.

### Next action {#input-next_action}

- Repeat the check of K3 after every change of the thunks, the link address or the target release.

### Evidence {#input-evidence}

- `host`: [Local run on Linux without a linked log: the kernel compiled and linked with the touch service that waits for interrupts, without undefined symbols, and K2 to K5 passed in QEMU without a panic. The virtual board has no confirmed touch controller, so the driver created its event source but stopped before it joined the line, and no interrupt was fired in a running XNU.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/package/iokit/Peripherals.cpp)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/prelink.py KEEP &amp;&amp; python3 tools/kernel_boot.py KERNEL --report REPORT</code>. Revision: `ee87846ed102c2925a38ad84192a76ce4c14cf78`.
- `host`: [With the interrupt of the pins, 1,000 passes without a finger read no register and asked for no timer. A burst of 21 reports that started at any access of a pass arrived complete and in order. Interrupts at any access of a stop reached nobody, and the consumer got only the end of the contact. A lost interrupt was made up for within 0.21 seconds, or 1.11 seconds before the line had worked once, and a line that was given up left the service polling with the contact intact. Every register access failed once with and without the line. All of it ran on a simulated board.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_touch.py)
  Command: <code>python3 tools/check.py touch digitizer</code>. Revision: `06f8c2bb4d34fddea63f421566dcbb60328a4940`.
- `host`: [Local run on Linux without a linked log. The 51 thunks still match IOHIDFamily of V57AP after the reader of slots moved into a part that the tools for the display use as well.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/hid_target.py)
  Command: <code>python3 tools/hid_target.py --apple APPLE --work WORK</code>. Revision: `566b4744d1ad8ca1b54571abf0f1e32a40eaad44`.
- `host`: [Both controllers are accepted with the product and the version that the phone reported on 2027-01-02. The program for gestures, each other's identity and another version are refused.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_touch_protocol.py)
  Command: <code>python3 tools/check.py touch_protocol board</code>. Revision: `79e56457e61fadfaac21684db713c83b20a00964`.
- `host`: [Local run without a linked log: the native kernel that Linux linked with the ABI of the kernel in its CPU subtype, SHA-256 00c04ee5bdec2e79cb32579eb87664848b80dfa0adc587c02fd587245d974717, passed tools/hid\_target.py against V57AP, and all 51 linked thunks matched. tools/hid\_bindings.py now refuses a native kernel with another subtype than 0xc0000002.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/linux-kernel.md)
  Command: <code>python3 tools/hid_target.py --apple /path/to/extracted-ipsw --work WORK</code>. Revision: `2408a8739a6a9787d492ce7972712882f318c9c0`.
- `host`: [Local run without a linked log: the native kernel that Linux linked, SHA-256 edb70e514ac239ad43d5e745964a962967c829f1d3b1345758fe6419cfbf3029, and com.apple.iokit.IOHIDFamily of V57AP from the pinned KernelCache gave 51 confirmed methods, none unconfirmed or mismatched, and all 51 linked thunks led to them.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/linux-kernel.md)
  Command: <code>python3 tools/hid_target.py --apple /path/to/extracted-ipsw --work WORK</code>. Revision: `83983e498c7337672de8679438acc71e01b4e6cc`.
- `host`: [The digitizer vtable, deferred initializer and five entry points were present in the native kernel. All 51 linked thunks referenced \_vm\_kernel\_slide and matched the source table.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53182488334/job/164689181279)
  Command: <code>python3 tools/link_kernel.py</code>. Revision: `c3d0cdff7416c5e07ef9e9486bf9e1903372e578`.
- `host`: [One run read the native kernel that it had linked with both patches of K5, SHA-256 2bf2ed01b41cc29f0dff2d9e4c86b9057cd2b45ff0d2ce4cb380cec682d7f8b6, and com.apple.iokit.IOHIDFamily of iOS 27.0.1 \(24A446, V57AP\) from the pinned KernelCache. 51 methods were confirmed, none was unconfirmed or mismatched, and all 51 linked thunks led to them.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53189435200/job/164711134272)
  Command: <code>python3 tools/hid_target.py --apple /path/to/extracted-ipsw --work build/unixnu/madrid/ios-27.0.1-24A446-v57ap/madrid</code>. Revision: `99e73479436de22d2fa5d05bbfa9d46f75f06063`.
- `host`: [The same check of the kernel without these patches, SHA-256 fdb873090e4bff162bf2d68da79a7a5afabd1f3a86657e8bdee004f14c7a7480, gave the same result for all 51 methods and thunks.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53186924134/job/164703208555)
  Command: <code>python3 tools/hid_target.py --apple /path/to/extracted-ipsw --work build/unixnu/madrid/ios-27.0.1-24A446-v57ap/madrid</code>. Revision: `007ff60b457746851f0bbfd58a1a6b1bacba9f72`.
- `host`: [Every condition of hid\_target.py, hid\_bindings.py and hid\_fetch.py was dropped or moved by one in turn, 134 changes in all. The synthetic tests found each of them.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_hid_target.py)
  Command: <code>python3 tools/check.py hid_target hid_bindings</code>. Revision: `0ef084548e2406b316b84ac6df0f0f3b50ceea5a`.
- `host`: [All 51 addresses matched com.apple.iokit.IOHIDFamily in the pinned V57AP KernelCache: 49 by their slots, the constructor and the destructor by the calls of the derived classes. The synthetic tests reject every single wrong address and every swap of two methods.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/hid-target.md)
  Command: <code>python3 tools/hid_target.py --apple /path/to/extracted-ipsw &amp;&amp; python3 tools/check.py hid_target</code>. Revision: `b09c11d8a98e05f9d313b547003787a88bc4b399`.
- `source`: [The offline checker accepts only the pinned raw KernelCache. It reports each method as confirmed, unconfirmed or mismatched and refuses unless all 51 are confirmed. Without --work it checks the table only and says so.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/hid_target.py)
- `source`: [HTTP range requests read only BuildManifest.plist and the KernelCache from the address in the OS profile. A KernelCache that differs from its pinned SHA-256 is deleted and refused.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/hid_fetch.py)
- `host`: [Simulated SPI and IOKit exercised both screens, failed starts and registration, backpressure, repeated shutdown and stale events after reopening. The protocol test decoded the report descriptors for both panels.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/digitizer.cpp)
  Command: <code>python3 tools/check.py digitizer touch_protocol</code>. Revision: `d4717d07279a99d60d8730dbe426311820f8aa49`.
- `source`: [board.toml now pins the decompressed kernel collection, and the K3 tool passes that pin to UniXNU. The made-up collection of the test takes the place of the pinned one.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_hid_target.py)
- `source`: [An I2C chip of the simulated board can have a device behind its identity that takes writes of several registers, or of up to 64 bytes to a single one, as the memory of the haptic driver does. Only tests/haptic.cpp adds one, so nothing changed for the screens and the amplifiers.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/PowerBoard.h)
- `host`: [Start, reports and stop of both screens hold their order with every register access damaged once.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/touch_power.cpp)
  Command: <code>python3 tools/check.py touch</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.
- `host`: [When IOKit ends the HID service by itself, the simulated device refuses every report. The digitizer then asks for a restart and closes without releasing contacts, so that the controller can be powered off. Before, the close never succeeded. The change was not compiled against XNU yet.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/digitizer.cpp)
  Command: <code>python3 tools/check.py digitizer touch_protocol</code>. Revision: `d26c46630fcbfa50e0b98d412c0ed5813c04df84`.

## GPU {#gpu}

`implemented`

Components: `AdrenoFirmware`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 850 v2 with its power processor \(GMU\). Both are driven by kits/ArtGpu of the SoC repository, the messages to the GMU by AdrenoFirmware and the page tables by ArmSmmu4K.
- gen81100\_gmu.bin, gen81100\_sqe.fw, gen81100\_aqe.fw and gen81100\_zap.mbn from the firmware of the phone. The repository has none of them.

### Configuration {#gpu-configuration}

- package/gpu is part of libmdr.a, and package/iokit/Gpu.cpp and MdrAccelerator.cpp are objects of the kernel. Nothing calls mdr\_gpu\_start or publishes the service yet. The GPU drivers of other boards stay off in configs/madrid\_defconfig.
- The owner of the service gives it the memory, the firmware, the table of clocks for the speed bin of the phone and the time limit of a submission.

### Procedure {#gpu-procedure}

- Run python3 tools/check.py gpu\_service gpu\_client gpu\_records accelerator supply. See docs/gpu.md.
- Run python3 tools/gpu\_target.py --apple APPLE for another release of iOS.

### Development findings {#gpu-findings}

- The stock device tree names the chip 0x44051401 and has four tables of clocks. Only the one with 26 steps up to 1450 MHz fits what Android reports on this phone, so its fuse does not have to be read for that.
- A service that cannot draw must not be published. Without Metal the compositor of iOS draws with the CPU, and it may no longer do that once it finds a service of this class. This was not tried.
- IOAcceleratorES of IOGPUFamily adds nothing to IOService in iOS 27.0.1. So the kernel takes only its name from the extension, and everything else from IOService.
- XNU calls a user client under a lock of the connection unless IOUserClientDefaultLocking is false. A thread that waits for a fence would then stop every other call of the same program.
- XNU is built for caches that are coherent with devices, so its own functions for them may do nothing. package/iokit/Registers.h has the instruction itself.
- A program that hangs the GPU twice without a finished submission in between gets no more. Three failures in a row would turn the GPU off for everybody.
- Submissions behind a lost one that had not started are sent again by the kernel, so a hang is only seen by the program that caused it.
- The GPU drivers in the component catalog support other generations. Adreno 850 needs its own backend below NativeMetal.
- The device tree names the chip without its slices. Linux and Android add the number of slices that answered, in bits 4 to 7, and Mesa looks for the sum, 0x44051431 with three. So a program that asks before the first start of the GPU is told to try again.
- Adreno 850 takes the commands of Adreno 840 except for one register, and its shaders differ in four points. The patches, the public source of each difference and the tests are in docs/native-metal.md of the SoC repository.
- A GPU that hangs keeps its GX domain on, and the GMU can no longer turn it off. Without that the stop is never confirmed. So the owner of the supplies turns the domain off, and the stop is checked again.
- An access that the SMMU has stopped is seen before the commands behind it count as done. The service reads which submissions have finished, then the SMMU, and only then reports them. After a fault all that were not reported yet count as cut off.
- The zap shader is loaded once and stays over a restart of the GPU, as in the driver of the vendor. The secure world is asked for its memory only at the end, and the supplies stay on until it has agreed.
- Commands see the buffers of the owner only. The firmware and the ring have privileged addresses, and a submission outside of the buffers is refused before it reaches the ring.
- Parts of the firmware of the GMU can share a page. They get one place in memory. A test found that joining them had left the list unsorted.

### Completion criteria {#gpu-completion}

- Command buffers of Metal finish and appear on the screen.

### Current limits {#gpu-limits}

- Simulated only. The real firmware never ran with this code, and neither the GPU nor its SMMU was ever used.
- Only the lowest step of clock and bandwidth is used. The protections BCL, CLX, ACD and TDCVS that higher steps need are missing.
- All programs share one address space until G2.1. The kernel refuses a buffer that is not theirs, but their commands can still reach it. The GPU stays on after the first program has opened it.
- The commands and shaders for Adreno 850 were only compared with those for Adreno 840. None ran on a GPU, no shader of iOS was compiled, and NativeAdrenoMetal.bundle was not linked with the patches.
- Only an Adreno 850 with three slices is supported, because the layout of the memory for tiles is public for that one only. An indirect draw whose shader reads the base vertex, the base instance or the number of the draw is refused, because the firmware no longer gives them.
- The end of a submission is found by looking every 2 ms, because the interrupt is not connected. Timestamps of the GPU and manifests of a submission are refused.
- Whether the sandbox of iOS lets a program open the service is not known.
- The kernel does not map the clock controllers GPUCC and GXCLK yet, so it cannot turn on the block of the GMU. The chip number, the table of clocks and the reserved memory of the zap shader are in docs/gpu.md but not in dts/stock.dtsi yet.
- No source confirms that the driver of the vendor ever asks the secure world to give back the memory of the zap shader.
- Whether the borrowed NativeMetal is fast enough is not known. docs/gpu.md says what to measure on the phone and which part can be replaced alone \(G3\). NativeMetal has the layout of memory fixed for a highest bank bit of 16 and does not read it from the kernel.

### Next action {#gpu-next_action}

- Give each program its own address space and limit the GPU when it is hot \(G2.1\).

### Evidence {#gpu-evidence}

- `host`: [The chip number and the memory for tiles follow the slices that the GPU reports: 1, 2, 3 and 4 of them give 0x44051411 to 0x44051441. Before the first start the answer is to try again, and a GPU that never starts is not ready.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_gpu_client.py)
  Command: <code>python3 tools/check.py gpu_client gpu_service accelerator</code>. Revision: `b059064378445a8a7b08e301bb76d8fdf69c5474`.
- `host`: [Run of the SoC repository at 25daee5350706ae9805c97a7a7fbd4fbb968df3e. NativeMetal and the compiler of Mesa were built with the patches for Adreno 850. 166 batches of commands agree with those for Adreno 840 in every word but the one register. All 704 registers that they write are described by Mesa for this generation, and ArtGpu protects none of them. The shaders differ in the four known points only. Four tests of the commands and three of the translator fail as they do without the patches.](https://github.com/JohnsonGee/UniXNU-sm8975-common/actions/runs/53327300033/job/165149501728)
  Command: <code>python3 tools/native_metal.py</code>. Revision: `b059064378445a8a7b08e301bb76d8fdf69c5474`.
- `host`: [Run of the SoC repository at 25daee5350706ae9805c97a7a7fbd4fbb968df3e. The Objective-C part and the commands, seven files, compiled for iOS with Xcode 26.6. The bundle was not linked.](https://github.com/JohnsonGee/UniXNU-sm8975-common/actions/runs/53327300033/job/165149502007)
  Command: <code>python3 tools/native_metal.py driver</code>. Revision: `b059064378445a8a7b08e301bb76d8fdf69c5474`.
- `host`: [The arm64e kernel linked on macOS with MdrGpu.o and MdrAccelerator.o. The superclass of the accelerator matched the components of V57AP \(K3\), and the same kernel prelinked \(K4\) and started in QEMU \(K5\). Nothing started the GPU service in it.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53321676590/job/165131644839)
  Command: <code>python3 tools/link_kernel.py &amp;&amp; python3 tools/gpu_target.py --apple APPLE</code>. Revision: `4a6013a81fdbb411bc8e3aefd783a8f043b08b50`.
- `host`: [Local run on Linux without a linked log. The whole kernel links without an undefined symbol. Its link map has MdrGpu.o, MdrAccelerator.o and GpuClient.o of libmdr.a, and the symbols include the tables of AGXAccelerator and AGXDeviceUserClient.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/link_kernel.py)
  Command: <code>python3 tools/link_kernel.py</code>. Revision: `e3f7b96c3e680e702dff6a1d1a39b24a62336a9a`.
- `host`: [iokit/MdrAccelerator.cpp, iokit/Gpu.cpp and gpu/GpuClient.c ran with real threads and locks on stand-ins for XNU and a small model of the GPU, with ASan and UBSan. Six programs with two threads each draw at the same time. A wait ends at its limit or with a signal and stops nobody else. Programs close while the GPU runs their commands. Memory that a program has already is used with its rights, and the caches are cleaned before and after. Every step of an allocation, the registration and the start fails once. All objects and bytes are given back each time.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_accelerator.py)
  Command: <code>python3 tools/check.py accelerator</code>. Revision: `609a801e0761d0f8e2d1a67140f47877ffdc50b7`.
- `host`: [Several programs use the GPU of the model below through the records of NativeMetal. Old handles, those of others, wrong and used addresses, commands outside of a buffer and submissions of an earlier start are refused. After a hang only the program that caused it loses its work, and the others finish. tests/test\_gpu\_records.py compares every record and number with NativeAdrenoABI.h of UniXNU.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_gpu_client.py)
  Command: <code>python3 tools/check.py gpu_client gpu_records</code>. Revision: `609a801e0761d0f8e2d1a67140f47877ffdc50b7`.
- `host`: [Buffers are mapped and removed while commands run. They reach the GPU again after a restart, also when the registers failed in the middle of a change. Memory is not given back before the SMMU has confirmed that the GPU no longer reaches it.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_gpu_service.py)
  Command: <code>python3 tools/check.py gpu_service</code>. Revision: `609a801e0761d0f8e2d1a67140f47877ffdc50b7`.
- `host`: [Local run on Linux without a linked log. In IOGPUFamily of V57AP the class IOAcceleratorES has 136 bytes and 168 slots, its superclass is the one of IOHIDDevice, which is IOService, and its constructor and destructor go on with the same functions of the kernel as those of IOHIDDevice.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tools/gpu_target.py)
  Command: <code>python3 tools/gpu_target.py --apple APPLE</code>. Revision: `609a801e0761d0f8e2d1a67140f47877ffdc50b7`.
- `host`: [The board code ran with the SoC kits, the HFI queues and the page tables of UniXNU against a simulated secure world, SMMU, GMU and GPU, whose every access to memory goes through the tables. Firmware and memory that do not fit are refused before any register is touched. Commands finish in order, also when submitted at random. A hang, the time limit, a wrong address, a crash or the watchdog of the GMU and each step of the start that fails end in a stop and a new start, three times at most. While any step of a stop is not confirmed, no submission is reported, no translation is removed and no supply goes off.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_gpu_service.py)
  Command: <code>python3 tools/check.py gpu_service</code>. Revision: `40df95436d8766a62e4c088a9aa08d312ccacda2`.
- `source`: [The order of the start follows kits/ArtGpu, whose registers and messages were compared with the msm\_kgsl module of OS4.0.37.0.XEOCNXM without running it. The streams and context banks are those of that module: stream 0 on bank 0 for the GPU and stream 5 on bank 2 for the GMU.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/package/gpu/GpuService.c)

## Network {#network}

`host-verified`

### Hardware and dependencies {#network-inputs}

- The radio chip 17cb:1111 behind PCIe root port 0, streams 0x1000 and 0x1001.
- amss.bin and amss20.bin from modem:/image/fig of the phone, which its owner supplies and which are not part of any repository.

### Configuration {#network-configuration}

- The node stays disabled and nothing calls the port or the loader yet.

### Procedure {#network-procedure}

- Run python3 tools/check.py links radio\_firmware here and python3 tools/check.py radio\_image radio\_boot in the SoC repository.
- With the files of the phone in a folder, MDR\_RADIO\_FIRMWARE=FOLDER python3 tools/check.py radio\_firmware checks them too.

### Development findings {#network-findings}

- The chip may use memory only after mdr\_radio\_dma, which comes after its route in the SMMU was checked. mdr\_radio\_load asks for that only after the copy of the firmware in the memory of the chip has passed the check.
- The chip tells its version in a register, and the version decides which file it gets. So the version need not be known before the first start.
- The public firmware of the WCN7850 and the QCC2072 has the two layouts that the check knows. Both are refused for their names, and accepted once their family is replaced in a copy.
- Both files of the phone release pass the check, each for its own version of the chip only. They have a loader in the first 512 KiB and the firmware behind it, end with their last segment, belong to WLAN.CNG and name the version in their variant. The check does not see a byte that changed inside of a segment or a loader from the other file. That is left to the chip, as planned.
- The radio is a WCN8850, which ath12k of Linux does not know yet. Bluetooth of the same chip is behind SPI, not a UART. The package of the phone has the firmware and the board files of both, see docs/vendor-parts.md.

### Completion criteria {#network-completion}

- Firmware starts, a network is found and packets pass.

### Current limits {#network-limits}

- Everything ran on a simulated chip with made-up firmware. The files of the phone were only read and checked, never started. No channel to the running firmware is open, so the PHY microcode, the patch for the security processor and the board file are not handed over. There is no Wi-Fi and no Bluetooth.
- Whether the chip starts with its MSIs turned off is only known on a phone.

### Next action {#network-next_action}

- Open the channels to the running firmware and give it its other files \(task N1\).

### Evidence {#network-evidence}

- `host`: [The port of the radio closes the line of the MSIs and the one of the link before it turns the chip off or starts it again, and no user is called afterwards.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/links.cpp)
  Command: <code>python3 tools/check.py links interrupts</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `source`: [Powers the chip, trains the link, checks its identity and maps its registers.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/package/links/RadioPort.c)
- `host`: [Both layouts loaded for both versions of the chip. Files for another chip or version, cut files and a segment out of range never got the chip any DMA. Without a confirmed route there was no DMA and no transfer. Each stage was refused, never ended or lost its link once, and every call failed once, without an effect, without a word about it or for good. The memory was free only after the radio was confirmed to be off.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/radio_firmware.cpp)
  Command: <code>python3 tools/check.py links radio_firmware</code>. Revision: `8cdb4b0ef7615a3ef736d5462a0751ed2edc2e8e`.
- `host`: [amss.bin and amss20.bin of OS4.0.37.0.XEOCNXM were accepted for version 1 and 2 of the chip and refused for the other one. Apart from this test, every one of 2300 shortened copies of each file was refused, and all segments matched the hashes in the files.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_radio_firmware.py)
  Command: <code>MDR_RADIO_FIRMWARE=FOLDER python3 tools/check.py radio_firmware</code>. Revision: `45538590d03f114eae20afb0c11c85cd72722db2`.
- `host`: [21 tests in the SoC repository at 2ae715a ran the check on good and damaged files and the start against a simulated chip that fetches from simulated memory: refused images, system errors, silence at each stage, wrong places in the event ring, a link that dies at each access and a lost answer to each read.](https://github.com/JohnsonGee/UniXNU-sm8975-common/blob/2ae715af7a4beb612d5dea495a397a2db29e27e4/tests/test_radio_boot.py)
  Command: <code>python3 tools/check.py radio_image radio_boot</code>. Revision: `8cdb4b0ef7615a3ef736d5462a0751ed2edc2e8e`.

## baseband {#baseband}

`planned`

### Hardware and dependencies {#baseband-inputs}

- The modem processor, its firmware partitions, and QRTR over GLINK.

### Configuration {#baseband-configuration}

- The supply table has the votes that the modem needs before its firmware runs.

### Procedure {#baseband-procedure}

- Follow task R1 in docs/roadmap.md.

### Development findings {#baseband-findings}

- The SoC repository starts the ADSP, opens GLINK channels and speaks QRTR on them since f528045. The start of the modem and its memory assignment are missing.
- package/remote/AdspService.c shows how the board votes, loads, restarts and releases memory for the ADSP. The modem needs the same and its memory assignment on top.
- The stock package has the firmware of the modem and of IPA 7.0. Calibration and identity are in modemst1, modemst2, fsg and fsc of each phone and in no package.

### Completion criteria {#baseband-completion}

- Registration, messages, calls and data each have a record of their own.

### Current limits {#baseband-limits}

- Nothing is implemented here. The EFS partitions of the phone must never be written.

### Next action {#baseband-next_action}

- Write the start and the memory assignment of the modem in the SoC repository \(task R1.1\).

### Evidence {#baseband-evidence}

Collect evidence using the next action.

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- Three amplifiers on one I2C bus and the driver of the haptic motor on another.
- The ADSP with one firmware for its device tree and one for its code, which its owner reads from the phone.
- The interfaces, clocks, pins and SMMU streams of the speaker, the earpiece and the microphones, read from the official firmware package and listed in docs/audio-hardware.md. They were not compared with a phone.
- The accelerometer, the gyroscope, the light and the proximity sensor behind the ADSP. Their chips, names and messages were read from the official firmware package and are listed in docs/sensor-hardware.md.

### Configuration {#audio-configuration}

- The nodes stay disabled and nothing calls the bus or the service of the ADSP yet.
- package/remote/AudioService.h refuses a route whose interface its owner leaves empty. mdr\_audio\_endpoints gives those of the earpiece and the microphones and leaves the speaker empty.
- package/remote/SensorService.h gives the sensors as HID reports to whoever opens it. No class of IOKit does.

### Procedure {#audio-procedure}

- Run python3 tools/check.py chip\_bus haptic adsp\_service audio\_service sensor\_service sensor\_files. See docs/adsp.md, docs/audio.md, docs/sensors.md and docs/haptic.md.

### Development findings {#audio-findings}

- The supply of the amplifiers also feeds the USB repeater. Their pins are pulled down before the supply goes off, because it may stay on for USB.
- Until the secure world has confirmed a stop, the ADSP may use its memory. Its votes, its reserved memory and the pages of the metadata stay until then. If only a part of the votes came back, all of them are sent again before the next stop.
- A service of the ADSP knows nothing of earlier requests after a restart. Each connection has a number of its own, and what is sent with an old one is refused.
- The watchdog interrupt of the ADSP is line 6 of the PDC. One that is still pending from the last run may cost one more restart.
- Sound uses a second channel of the ADSP, adsp\_apps. Its memory is free only when the ADSP has confirmed the end of the mapping or the secure world the end of the ADSP. So the end of a sound is reported after the shutdown, while the other users of the ADSP hear of it before.
- The speaker and the earpiece share one serial interface with slots, so only one of them can play. The amplifier at 0x34 is at the top and is the earpiece too, 0x35 is at the back and 0x36 at the bottom. Both speaker switches are high for the speakers and low for the earpiece.
- The firmware of the ADSP contains capi\_tfadsp\_rx, the protection of the maker of the amplifiers, and the container tfa98xx.cnt brings an empty patch for the chips. The protection of the speakers therefore seems to run in the ADSP. In the tuning file it is module 0x1700B911 in front of the interface and 0x1700B912 behind the feedback of the amplifiers, and the values of each phone arrive as parameter 0x1800B921. ArtAudio has neither module, so its chain must not drive the speakers.
- The vendor forbids the ADSP to change the duration of a frame, which Linux allows with the second word of parameter 0x08001B2F. ArtAudio does as the vendor since c0aaafd. The vendor also sets 0x08001B12 to 0 and 0x08001B13 to 2 and 0 for every interface. No public source explains them, so ArtAudio does not send them.
- The table of IOHIDEventDriver in the kernel of iOS 27.0.1 \(24A446, V57AP\) has the HID usages 0x73 for acceleration and 0x12 for proximity on the sensor page, but neither 0x76 for rotation nor 0x41 for light. So the gyroscope shares a HID device with the accelerometer, and light needs a driver of its own. This was read and not run.
- iOS counts acceleration with the opposite sign of Android, so a phone on its back measures -1 G. The reports turn all three axes around. Reading 27 of docs/phone-tasks.md showed that the accelerometer of the phone follows Android. The sign of the gyroscope was not read.
- After ten messages without a confirmation nothing more is sent to a port of the ADSP. The simulated service for sensors confirms when it is asked to, as a real one has to.
- The rear screen has a light sensor of its own, ambient\_light\_back. The settings of the vendor name no default for it, so the service asks for any sensor of that type and keeps the first one. Two chips have this name. The sensor program of the vendor uses only proximity samples with quality 3, and so does ours.
- The list of sensor settings also names the touch chip of the main screen, with its interrupt pin 158. The ADSP may read that chip while our touch driver owns it, so remote/SensorFiles leaves out that file and its line in the list. Nothing else of the files is changed.
- The ADSP asks for files over a third channel, fastrpcglink-apps-dsp. A request comes as the answer to a call that we keep open, so the service looks every 2 ms while files are read. What the ADSP wants to write is refused, and after a crash it reads everything again.
- The ADSP loads only the settings that parsed\_file\_list.csv names, and reads a file of the vendor again when its date differs from the one in sns\_reg\_config. That can replace a calibration by the value of the vendor. So a copy for the ADSP needs all files of the registry together, the date 1230768000 of the official package for the files of the vendor, and none of the groups of the touch controller.
- The driver of the motor lets the chip follow the resonance and count the half waves itself, so a pulse ends within 2 s even if nobody calls again, and no wave of the vendor or calibration of the phone is needed. After a loss of its settings the chip would play whatever its memory holds, so they are checked before every pulse.

### Completion criteria {#audio-completion}

- Speakers, microphones and the motor work with the protection of the vendor.

### Current limits {#audio-limits}

- The chips are powered and identified on simulated hardware. The setup and protection of the amplifiers are missing, and no interface of the chip leads to them yet.
- The motor was driven in simulation only, with the registers and settings that the driver of the vendor has for the AW86938S. The stop at once in 0x08 and the state of the brake are known from the public data sheet of the AW86938 only. The boost converter runs only for taps, as the vendor has it, and stays off for long vibrations.
- The ADSP starts, stops and restarts in simulation only, against models written from public Linux sources. Nothing in the kernel calls it, no firmware was loaded, and the drivers were not compared with those of the vendor.
- The sensors were simulated too, after public descriptions of the messages. The numbers and fields of the messages agree with the definitions in the libraries of the vendor. The service that gives the ADSP the settings of its sensors follows the public driver of Linux and the public library of Qualcomm. The simulated program asks in the steps that were read from the firmware of the phone, but that firmware never ran against it. The copy of the calibration was tried with made-up files only. The service has no interface sns\_registry, and answers one program of the ADSP only, not the one for sound.

### Next action {#audio-next_action}

- Add the protection of the speakers and its feedback to the chain, and write the small driver for the microphones. Compare the formats with the phone later \(A2.3\).
- Count on the phone whether the list of the sensor registry is complete. Then read the calibration without changing it, and give the ADSP the copy in memory \(A3\).
- Give the haptic driver the resonance of this phone from its calibration, and connect it to the kernel \(A2\).

### Evidence {#audio-evidence}

- `host`: [With interrupts the service looks at a quiet ADSP once per second and at one that owes an answer after 100 ms, instead of every 10 ms. Start, crash, hang and restart pass as before. A lost interrupt only delays the work until the next look, and a line that stays broken brings the polling back. Sound and its end arrive in time with interrupts as well.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_adsp_service.py)
  Command: <code>python3 tools/check.py adsp_service audio_service</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `host`: [The motor still passes with the code of the GPU in the same library.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_haptic.py)
  Command: <code>python3 tools/check.py haptic</code>. Revision: `40df95436d8766a62e4c088a9aa08d312ccacda2`.
- `source`: [The driver of the vendor in OS4.0.37.0.XEOCNXM was read and not run. It treats the identity 0x9381 of the phone apart from 0x9380: the compensation of the battery voltage is bit 7 of 0x4d instead of bit 6 of 0x4c, where the phone's chip has another function. The device tree expects 130 Hz. The sum and the eleven waves of haptic\_ram.bin were checked, and the taps of the vendor differ in the wave and not in the strength. Nothing is set back after a wave: each start writes its own mode, brake, boost and compensation. Bit 4 of 0x08 is written as 0 once, because the device tree does not ask for the automatic boost, and bit 3 is never written.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/haptic-hardware.md)
- `host`: [All orders of both buses and both touch screens keep the shared supplies right, with every access damaged once.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/chip_bus.cpp)
  Command: <code>python3 tools/check.py chip_bus</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.
- `host`: [A simulated ADSP offers only sensors whose file it has read, in the steps of the firmware, through remote/AdspService and ArtRemote/Files. It gets all files of the vendor except the one of the touch controller, also in the list. It reads everything again after a crash at six places, and while sound plays on its own channel. Memory that does not fit the calls stops the start before anything is turned on. With a copy of the registry it loads and saves as the firmware does. Each file has the date of the official package, so it parses nothing again and keeps the calibration, also over a restart. With another date its defaults replace the calibration. What it made of the file for the touch controller is not in the copy, and a copy without a file of its list is refused. After a crash at ten different places each file is the old or the new one. Nothing can be written outside that folder.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_sensor_files.py)
  Command: <code>python3 tools/check.py sensor_files sensor_service adsp_service audio_service</code>. Revision: `fe368ff5286e7b41e600639cee5f77ed50b53077`.
- `host`: [On a simulated chip with its own clock, pulses start and end on time at resonances of 117, 130 and 143 Hz. Taps play all samples that the file has for their wave, in turn with pulses and with or without a charger, each with its own converter, mode, gain and compensation. The file is made by the test. A changed byte, an address outside the file or a bad cell in the memory of the chip stops the start. Whatever the millisecond of a cancel, only later pulses play. If the stop is late, has to be forced, never comes or the supply does not confirm its end, nothing starts again before a confirmed stop. Every register access of a start, two pulses, two taps, a cancel and a stop was damaged once, in two ways: no pulse got longer, and none that had waited was played after the repair.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/haptic.cpp)
  Command: <code>python3 tools/check.py haptic</code>. Revision: `b040eb3cfee495abf64816fb589f2ac327d60869`.
- `host`: [The service and the SoC kits start a simulated ADSP. Firmware out of its memory, places that overlap and missing files are refused before any access. No readiness within five seconds, a crash, a hang and a damaged link end every session, and the ADSP starts again, at most three times in a row without success. Every vote, mailbox text, load and secure call failed once: the next start worked, and memory and supplies were released only after a confirmed stop.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_adsp_service.py)
  Command: <code>python3 tools/check.py adsp_service</code>. Revision: `7a3092e2bd49bc784a46934afd4d87757d266086`.
- `host`: [A known wave goes from memory through the board code, the SoC kits and a simulated ADSP to a wire with four slots and back, and every sample of both channels is the same. At 16 kHz in memory and 48 kHz on the wire every third sample is that of the memory. Missing samples are silence. After a stop, also from within a callback, no samples are asked for, and the end is reported once. After a crash, or a command without an answer for five seconds, the memory is free only when the ADSP is off, and a new sound plays after its restart.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_audio_service.py)
  Command: <code>python3 tools/check.py audio_service</code>. Revision: `3fe97aa3f74b475d4b24cb5f374258f6139e0d1b`.
- `host`: [With the interfaces of the phone the speaker is refused. The earpiece plays into slot 0 of 4 with 32 bits at 48 kHz on interface 4, with clock 0x508 at 6,144,000 Hz, and the two microphones record from interface 1 of the codec group 10, each as docs/audio-hardware.md has it.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_audio_service.py)
  Command: <code>python3 tools/check.py audio_service</code>. Revision: `54d05f6e27b6f4d743bcfcf42d1fa163afefc8f6`.
- `host`: [A fifth sensor, the light beside the rear screen, is found although it is no default one and a second chip offers the same type. Proximity samples with a quality below 3 give no report.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_sensor_service.py)
  Command: <code>python3 tools/check.py sensor_service</code>. Revision: `3d1e6b83b328389c06f844b326031323bf00600b`.
- `host`: [Four simulated sensors are found, turned on and read through the ADSP service. A HID parser of the test reads the descriptor and gets every sample back in the unit of HID. An identifier that two sensors have is refused. Reports that are not taken come again as a whole and in order, and a full queue drops whole messages only. Time never goes back, and after a crash, the end of the service or a sensor that was turned off nothing comes that had waited.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_sensor_service.py)
  Command: <code>python3 tools/check.py sensor_service</code>. Revision: `063f865634302fcdf6a3283598211f7325c08eed`.
- `host`: [The interfaces, slots, clocks and pins agree between the device tree, the audio configuration, the tuning file and the vendor libraries of OS4.0.37.0.XEOCNXM. The memory of the ADSP, the SMMU streams of the audio memory and the pins in dts/stock.dtsi match that tree.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/audio-hardware.md)
  Command: <code>python3 tools/stock_diff.py /path/to/merged-0.dtb &amp;&amp; python3 tools/memory_map.py /path/to/merged-0.dtb</code>. Revision: `dffeeac172775b9912ff459d437e5d9ba10490f5`.
- `host`: [The message numbers and fields of the sensor kit agree with the tables in the vendor libraries of OS4.0.37.0.XEOCNXM. The list of settings names 46 files, of which 45 exist, and the four sensor types in use have a default. The order in which the ADSP reads its files comes from its disassembled firmware, which was not run.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/sensor-hardware.md)
  Command: <code>python3 tools/check.py sensor_service</code>. Revision: `e8f0b83c88f5e039bcb0b74a73b0e0faf1266bca`.
- `source`: [The firmware of the sensor program in OS4.0.37.0.XEOCNXM was disassembled and not run. Its tables of methods, the calls for files with their parameters, the buffer of 4096 bytes, the error numbers that it tries again and its use of sns\_registry come from there. sns\_registry is not needed, because no file of this release asks for a property. The stream number 5 comes from the device tree.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/sensor-hardware.md)
- `source`: [The part of the sensor program in OS4.0.37.0.XEOCNXM that writes, loads and renews its settings was disassembled and not run. The mode, the size of a write, the trial file, the names of the files, the list parsed\_file\_list.csv and the rules for versions and dates come from there.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/sensor-hardware.md)

## Power {#power}

`host-verified`

### Hardware and dependencies {#power-inputs}

- The regulators, clocks, power domains, resets and pins of the stock device tree of OS4.0.37.0.XEOCNXM.

### Configuration {#power-configuration}

- package/power/Supply.c holds the steps of 39 blocks. package/board/BoardData.inc is generated from dts/madrid.dts and limits every voltage.

### Procedure {#power-procedure}

- Run python3 tools/board.py and python3 tools/check.py supply board stock\_diff. See docs/stock-diff.md to compare merged device trees.

### Development findings {#power-findings}

- All 2,349 selected properties of OS4.0.37.0.XEOCNXM match the public subset. Comparing referenced paths and arguments avoids false changes when phandles are renumbered.
- The hardware keeps only the last vote of the kernel for a resource, so one owner sends all votes.
- The mailbox of the AOSS belongs to all drivers that start a processor. It is the last of the windows in package/power/PowerState.h, and the supply table does not use it.
- Until mdr\_supply\_release shared levels stay at their highest vote, because nobody here knows what the firmware and the CPU depend on.
- Every supply, clock, reset, domain, path and pin of a used node has a step or a written reason.
- The firmware of the GMU turns the GX domain of the GPU on and off. mdr\_supply\_gx\_off turns it off when the GMU no longer can, and only while the block of the GMU may be on.

### Completion criteria {#power-completion}

- Each block turns on and off on a phone, and sleep lowers the votes.

### Current limits {#power-limits}

- Cross-release changes were simulated. MdrPeripherals linked into XNU, but no vote has been sent to hardware. Sleep and frequency changes are missing.

### Next action {#power-next_action}

- Compare the initial state of the supplies and of DMA with readings from a phone \(H3\).

### Evidence {#power-evidence}

- `host`: [The work loop runs a pass of the touch service after an interrupt or when its timer ends, and cancels the timer when there is nothing to wait for. Without a confirmed controller it changes no register, as before.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/package/iokit/Peripherals.cpp)
  Command: <code>python3 tools/check.py virtual_board</code>. Revision: `06f8c2bb4d34fddea63f421566dcbb60328a4940`.
- `host`: [The numbers of the interrupts in package/power agree with dts/madrid.dts, where the pins, the signals of other processors and the PCIe port have extended SPIs as in the tree of OS4.0.37.0.XEOCNXM. The one for MSIs is an assumption, which the board file marks.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_board.py)
  Command: <code>python3 tools/check.py board</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `host`: [The access to registers moved to package/iokit/Registers.h, which the GPU uses too. The driver behaves as before on the made-up board: without a phone it changes no register.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/package/iokit/Peripherals.cpp)
  Command: <code>python3 tools/check.py virtual_board</code>. Revision: `609a801e0761d0f8e2d1a67140f47877ffdc50b7`.
- `host`: [The GX domain of the GPU can be turned off only while the block of the GMU may be on. A refused, lost or late answer is passed on and the call can be repeated. Nothing else changes.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_supply.py)
  Command: <code>python3 tools/check.py supply</code>. Revision: `40df95436d8766a62e4c088a9aa08d312ccacda2`.
- `host`: [The device tree changed only in the firmware versions of the two touch controllers. The steps of the supplies still agree with it.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_supply.py)
  Command: <code>python3 tools/check.py supply board</code>. Revision: `79e56457e61fadfaac21684db713c83b20a00964`.
- `host`: [The pinned OS4.0.37.0.XEOCNXM tree matched the 2,349 selected properties. Synthetic changes, missing entries and duplicates were reported by peripheral.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/stock-diff.md)
  Command: <code>python3 tools/stock_diff.py /path/to/merged-0.dtb &amp;&amp; python3 tools/check.py stock_diff</code>. Revision: `dffeeac172775b9912ff459d437e5d9ba10490f5`.
- `host`: [The steps agree with the device tree, and every order and every fault ends with the recorded state.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_supply.py)
  Command: <code>python3 tools/check.py supply board</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## charging {#charging}

`host-verified`

### Hardware and dependencies {#charging-inputs}

- The gauge BQ27Z561, the charge pump SC8585, eight temperature sensors, the SoCCP firmware, and optionally the 40 charging modules from the user's own phone.

### Configuration {#charging-configuration}

- The charger node is disabled. The charge pump also needs xiaomi,allow-charge-pump.

### Procedure {#charging-procedure}

- Run python3 tools/check.py battery charger charging\_service soccp. With MDR\_MODULES and MDR\_TREE also run python3 tools/check.py charging.

### Development findings {#charging-findings}

- The fast charging policy of the vendor runs unchanged on a small Linux runtime. Its writes pass a list of allowed registers.
- The thermal service of Android is not part of the modules and was written anew. The guard reads the gauge by itself and stops the pump.
- The watchdog of the pump, which the vendor mostly leaves off, is started and read back before the pump.
- Seven more vendor modules run wireless charging. They exist for pages of 16 KiB and need 20 Linux functions beyond the 228 that package/charging/linux has.

### Completion criteria {#charging-completion}

- Gauge and temperatures agree with Android, then normal charging, then the watchdog at low power, and only then full power, all with a log.

### Current limits {#charging-limits}

- MdrBattery and the charging runtime linked into XNU. Runtime tests use the emulator and stand-ins. The private protocol of the vendor and wireless charging are not supported.

### Next action {#charging-next_action}

- Compare gauge and temperature readings with Android on a phone whose owner agreed, after H3 \(P1.1\).

### Evidence {#charging-evidence}

- `host`: [The thread of the charging modules sleeps until an interrupt of the firmware or the charge pump, and looks by itself every 10 seconds, or after 100 ms while it charges or waits for an answer. 20 interrupts of the pump after a rest were served without a look in between. With an interrupt that delivers nothing it found the events by itself and went back to polling.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/battery.cpp)
  Command: <code>python3 tools/check.py battery soccp</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `host`: [Time, threads, locks and the log of the stand-ins for XNU moved to tests/KernelFixture.h, where the test of the GPU uses them too. All five tests of the battery pass with them.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_battery.py)
  Command: <code>python3 tools/check.py battery</code>. Revision: `609a801e0761d0f8e2d1a67140f47877ffdc50b7`.
- `host`: [Limits, guard and restart of the charging services hold for failing sensors, gauges and pumps.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_charging_service.py)
  Command: <code>python3 tools/check.py battery charger charging_service soccp</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## usb {#usb}

`host-verified`

### Hardware and dependencies {#usb-inputs}

- The controller at 0xa600000, its two PHYs and the repeater in the PMIC, stream 0x40.

### Configuration {#usb-configuration}

- The node stays disabled and nothing calls the port yet.

### Procedure {#usb-procedure}

- Run python3 tools/check.py links here and python3 tools/check.py usb usb\_device in the SoC repository.

### Development findings {#usb-findings}

- The embedded debugger can own the high speed PHY. The port then leaves it and its supply alone and refuses to start.
- A buffer that a host may still fill comes back only after the controller has reported the end of the transfer, has halted or was reset. mdr\_usb\_off ends the transfers, then stops or resets the controller, and only then releases the rest.
- The SoC kit knows no descriptors. Whoever calls mdr\_usb\_device first has to bring them, and the 16 KiB for the kit as well as all buffers have to lie in DRAM that mdr\_smmu\_map\_memory has mapped.

### Completion criteria {#usb-completion}

- A computer recognizes the phone, and the plug works on both sides.

### Current limits {#usb-limits}

- Everything ran on simulated hardware only. Descriptors, a function and the driver of iOS are missing. The number of endpoints and the sizes of their buffers are only known on a phone.

### Next action {#usb-next_action}

- Find out whether the USB driver of V57AP can take over the controller \(task U1\).

### Evidence {#usb-evidence}

- `host`: [The USB port still passes on the made-up board, whose PCIe port now has lines for MSIs and for the loss of the link.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/links.cpp)
  Command: <code>python3 tools/check.py links</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `source`: [Starts and stops the controller and both PHYs in the order of the vendor and the driver of the kit between them.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/package/links/UsbPort.c)
- `host`: [SuperSpeed ran with the device driver of the kit, high speed without it. Every call of a start and a stop failed once, without an effect, without a word about it or for good, also with a controller that does not halt. The memory of the driver was free whenever the port said that it is off.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/links.cpp)
  Command: <code>python3 tools/check.py links</code>. Revision: `8cdb4b0ef7615a3ef736d5462a0751ed2edc2e8e`.
- `host`: [30 tests ran the device driver against a simulated controller and host in the SoC repository at 3bc6d9c: control transfers in all directions, a full queue, cancelling, halts, bus resets, sleep, unplugging, lost reports and a controller that does not halt. Each register access and each command failed once. Every buffer came back once, and the simulated controller had given it up before.](https://github.com/JohnsonGee/UniXNU-sm8975-common/blob/3bc6d9cc4e4835fd1eede6d465853618d4920973/tests/test_usb_device.py)
  Command: <code>python3 tools/check.py usb usb_device</code>. Revision: `5506a7a34f9dc073a36d573cf866f6c74607591c`.

## camera {#camera}

`host-verified`

### Hardware and dependencies {#camera-inputs}

- Four cameras, the vendor's sensor module files for their power sequences, CSID-lite 0, IFE-lite 0 and stream 0x1800.

### Configuration {#camera-configuration}

- The nodes stay disabled and nothing calls the capture yet.

### Procedure {#camera-procedure}

- Run python3 tools/check.py camera\_power links.

### Development findings {#camera-findings}

- The tele camera releases its reset before its clock, the other three the other way round.
- The test generator uses the same path to memory, so supplies, SMMU and capture can be checked before any sensor runs.
- The package has the settings of nine sensor modules for the four cameras in the format of the camera stack of Qualcomm. Nothing here reads it yet. The phone that was read has the modules wide\_c, front\_b, ultra\_a and tele\_a.

### Completion criteria {#camera-completion}

- The test pattern, then RAW images of each camera arrive in memory.

### Current limits {#camera-limits}

- Simulated hardware only. Sensor settings are data of the vendor and not included. There is no image processing.

### Next action {#camera-next_action}

- Capture the test pattern on a phone \(task C1\).

### Evidence {#camera-evidence}

- `host`: [The cameras still pass on the made-up board, whose PCIe port now has lines for MSIs and for the loss of the link.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/links.cpp)
  Command: <code>python3 tools/check.py links</code>. Revision: `918e71843f88dea72f2172e2e1ae2e33d599734a`.
- `host`: [The storage of the made-up board takes the requests READ\(10\), WRITE\(10\) and SYNCHRONIZE CACHE\(10\), its USB port can have the device driver of the SoC kit, and its radio can lose the link, the route or its identity while it runs. All sequences of the cameras pass as before.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/links.cpp)
  Command: <code>python3 tools/check.py links</code>. Revision: `8cdb4b0ef7615a3ef736d5462a0751ed2edc2e8e`.
- `host`: [The power steps of all four cameras agree with the sequences read from the vendor's files.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/data/camera-power.json)
  Command: <code>python3 tools/check.py camera_power supply links</code>. Revision: `9c6316e5d2933686c5f87cfa28cf4a84efc39e10`.

## Image assembly {#packaging}

`host-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- The kernelcache of 24A446 for V57AP, which every user downloads from Apple, and the limits of the boot partitions.
- A prelinked kernel with the report of tools/prelink\_check.py, the folder that tools/boot\_layout.py made and MADRID\_PHONE.fd.

### Configuration {#packaging-configuration}

- The archive and its hashes are in os-profiles/ios-27.0.1-24A446-v57ap/profile.toml. There is no \[payload\] and no \[bootimg\] table yet.
- tools/phone.toml has the addresses and limits of the boot loader of OS4.0.37.0.XEOCNXM, read from its files.

### Procedure {#packaging-procedure}

- Run python3 tools/check.py phone\_image boot\_image.
- Make an image as described in docs/phone-image.md. Nothing in this step connects to a phone.
- For the first start on a phone make one without a kernel, python3 tools/phone\_image.py --probe OUTPUT. It needs no reading and no file of Apple.

### Development findings {#packaging-findings}

- tools/phone.toml has the build of the release and the SHA-256 of its boot.img. Both agree with the signed partial and full update packages on the server of Xiaomi, whose lists of 67 images are the same. The SHA-256 of payload.bin is the one that the full package states, its 12 GB were not read.
- scripts/prelink\_pairs.json also has the reviewed pairs for IOMobileGraphicsFamily and IOSurface. The virtual display needs these two extensions, and the kernel with them holds 291 pairs. On the phone nothing uses them yet.
- tools/phone\_image.py refuses an Apple device tree whose /chosen/ram-log is missing or not the place of ramoops in the phone. Without it a kernel that stops early would leave no reason.
- The record MDRPHONE in the firmware is at version 2 and has the seconds until the watchdog restarts the phone: 120 with a kernel, 60 without one, 0 for never. Firmware and tool of different versions refuse each other, so both have to be made again.
- scripts/prelink\_pairs.py stands in front of XnuPrelink and gives it the reviewed pairs for V57AP. The configuration area has the findings and the evidence of K4. Every original address has one counterpart of its own, without exceptions: the one that seemed to be a second copy was the destructor of OSMetaClassMeta. A row with the field automatic replaces a wrong choice of the matcher, and left\_out names a pointer to a component that is not included, with the reason why nothing uses it.
- scripts/prelink\_pairs.json has the pairs that the sandbox needs as well. An import of a component that the matcher resolved without a complaint can still be wrong, so the sorted import table of every new component has to be compared with the names.
- The size in the ARM64 header has to cover the firmware and what follows it. An image without a device tree does not say which phone it is for and is refused.
- The boot loader unpacks a gzip kernel to 0xc7880000 and has room for 189,648,896 bytes before the ramdisk of vendor\_boot. Xiaomi ships a version 4 header, an empty ramdisk and no command line.
- Its code handles fastboot boot and refuses it on a locked phone. If the image cannot be loaded, it marks the slot in use as unbootable, as the public source of Qualcomm does. It then restarts into the other slot if that one is marked successful and bootable, otherwise it stays in fastboot. A wrong signature is no such failure on an unlocked phone. fastboot set\_active clears the mark, and fastboot boot clears it before it loads an image. The version and patch level come from the signed data at the end of the boot partition in flash. Without it the 0 in our header would count as a failed load. With fastboot boot only boot comes from the computer. init\_boot, vendor\_boot and dtbo are still read from flash, so root in init\_boot stays active when boot.img of the vendor is started this way. This was read in the boot program of OS4.0.37.0.XEOCNXM and not run.
- The packaging step of UniXNU needs a Mu-Silicium checkout and an external mkbootimg, so tools/phone\_image.py writes the header itself. It takes the finished image apart again and compares every part with the inputs.
- The same inputs gave another image on Ubuntu 24.04. With -C its mformat 4.0.43 fills the last sector from memory that it never set, with addresses of its stack. tools/qemu.py makes the empty file itself and leaves -C away. It also copies one file after the other, because mcopy -s takes them in the order of the file system.
- The record of the image has version 3 now. It adds where XNU looks for the record of Android, or zero. tools/phone\_image.py refuses a layout whose device tree names another place, or has the property without the range.

### Completion criteria {#packaging-completion}

- An image that fits the boot partition is built from a clean checkout and can be started without writing to the phone.

### Current limits {#packaging-limits}

- The image for a phone was made on this computer from the DRAM banks of that phone. It ran in QEMU only and is not published.
- Only a kernel and its device tree are packed, no RAM disk and no trust cache. Whether the boot loader accepts such an image is not known.

### Next action {#packaging-next_action}

- Find out whether the boot loader of the phone allows a temporary start, once its owner agreed to that one test \(B4\).

### Evidence {#packaging-evidence}

- `host`: [The image without a kernel is the firmware with a record of its screen and its seconds, and is the same each time. It names no memory and needs nothing of Apple. In QEMU its picture counts down.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_phone_image.py)
  Command: <code>python3 tools/check.py phone_image phone_firmware</code>. Revision: `31b04ca06dd594cd344eb9b92a9e1bf703701e40`.
- `host`: [tools/phone\_image.py writes entry.img next to boot.img. It has the same firmware and kernel, at the place where the boot program puts them, leaves the place of the device tree as it is and keeps 13 MiB free for the record of Android. No part overlaps another or the memory of the firmware, and a layout without room for the record is refused.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_phone_image.py)
  Command: <code>python3 tools/check.py phone_image</code>. Revision: `8d05eaf87db6051f477759b0e2b5c902f1590d66`.
- `host`: [Local run without a linked log: the image from the layout of a phone and the kernel of K4 has 27,504,640 bytes, 27 percent of the boot partition, and reads back. It has components of Apple and is not published. It was not sent to the phone.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/phone-image.md)
  Command: <code>python3 tools/phone_image.py LAYOUT KERNEL OUTPUT --report REPORT</code>. Revision: `a22c36608a5cd374a22c18f82a6c3884bd25f45f`.
- `host`: [Images from a made-up firmware, kernel and layout were read back field by field, the same inputs gave the same image, and a wrong layout, kernel, firmware, size or place was refused. Without any single one of its 23 checks a test failed.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_phone_image.py)
  Command: <code>python3 tools/check.py phone_image</code>. Revision: `ff986602f97cec462db3250efa28b7f06c6ac28d`.
- `host`: [Local runs without a linked log: an image with the prelinked kernel of 93192192 bytes and a synthetic layout has 27504640 bytes, 27 % of the boot partition. In QEMU 10.0.13 with the addresses of the phone and the device tree of the virtual board this kernel started up to MdrPeripherals, also with the stock device tree whose memory and interrupt controller were replaced. With the stock tree as it is, no layout and so no image was made.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/phone-image.md)
  Command: <code>python3 tools/phone_image.py LAYOUT KERNEL OUTPUT --report REPORT --firmware MADRID_PHONE.fd --synthetic</code>. Revision: `ff986602f97cec462db3250efa28b7f06c6ac28d`.
- `host`: [Made-up images with the headers 0 to 4 are read back. Cut images, repeated fields, sizes that disagree, overlapping addresses, damaged firmware and other phones are refused. The images are the same, byte for byte, as those of mkbootimg 34.0.5 from Debian and 34.0.4 from Ubuntu.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_boot_image.py)
  Command: <code>python3 tools/check.py boot_image</code>. Revision: `0fac2abe2a48b74685e33ab7c63dc0cd303d76fc`.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- The screen of the boot loader, its watchdog and the reserved memory for logs.

### Configuration {#diagnostics-configuration}

- patches/xnu/ram-log.patch draws the log of a DEVELOPMENT kernel on the lower half of the screen that the boot arguments name.
- patches/xnu/ram-log.patch keeps the log of a DEVELOPMENT kernel in the memory that /chosen/ram-log names, as base and size of 64 bits each. tools/boot\_layout.py takes the place from \[log\] of the plan, tools/kernel\_boot.py has one for QEMU.
- CONFIG\_XNU\_DT\_PANIC\_REGION is set. The region is not described in the device tree, because the log in memory has the panic already.

### Procedure {#diagnostics-procedure}

- Run python3 tools/check.py boot\_log ram\_log stop\_test. After K4 run tools/stop\_test.py with the prelinked kernel. docs/boot-log.md lists the stages and says how to read the log.
- Follow tasks B4 and B5 in docs/roadmap.md.

### Development findings {#diagnostics-findings}

- tools/stop\_test.py starts the virtual board with the same memory and the one processor of the other tests, whatever the options of tools/kernel\_boot.py are.
- On 2027-01-02 the owner held the power key with volume down in Android. The screen stayed black for a long time, /sys/fs/pstore was empty afterwards, the clock had lost its time and the boot reason was only reboot. The phone had lost all power. How long the keys were held is not known. This is the report of the owner, without a log.
- The phone still had the complete log of an older restart with the same keys, and logs of kernel panics, in /data/vendor/diag. So a warm reset by keys or by the watchdog can keep the log there, and an empty /sys/fs/pstore does not mean that it is lost.
- Read in the official package: after a warm reset xbl looks at a mark in a register. If it asks for a small dump, the dump program saves a few regions to the minidump or blackbox partition, among them the 2 MiB of ramoops, with a black screen, and then resets the phone hard. hypsys\_vendor of Android copies them to /data/vendor/diag. So the boot program writes to storage by itself.
- Read in the official package: UEFI sets the mark to a full dump, or clears it if the phone does not allow dumps, and LinuxLoader leaves it alone. Inferred, not seen on a phone: a warm reset out of our image would then wait for a PC over USB without a limit and with the watchdog off. So our firmware clears the mark before it turns the watchdog on.
- Nobody should practise the keys for a forced restart. If a test hangs, the advice is the power key alone for about 12 s: a hard reset that loses the log and never waits for a PC.
- The first runs with MADRID\_PHONE.fd and the device tree of the virtual board, without ml-timeout-global-scale, ended in a panic about interrupts that were held disabled for more than 625 us. It was QEMU that was slow around ml\_wait\_max\_cpus, not the drawing: the kernel before and after the change panics at the same place. ram-log.patch nevertheless takes the time for drawing out of that measurement.
- DarwinBoot starts XNU with a boot picture. The console of XNU then takes the screen and shows no text there, not even with -v. So ram-log.patch goes on drawing until that console is really turned on.
- A panic with its backtrace is longer than the screen. ram-log.patch stops when the screen is full, so that the first line stays.
- The public display driver for SM8975 turns auto refresh off when it takes over the picture of the boot loader. This suggests that the boot loader leaves it on and that what we write appears. Not tried on a phone.
- Read in the official package, not tried on a phone: a normal restart is a hard reset that cuts the power of the memory, so the log is lost. The stock kernel calls PSCI SYSTEM\_RESET, and bl31 sets the power chip to a hard reset. The boot program sets a hard reset for the power key alone, about 12 s, and a warm reset for the power key with volume down, about 5 s.
- bl31 refuses a warm reset over PSCI if the phone does not allow crash dumps. After a crash the stock kernel lets the watchdog reset the phone instead.
- The boot program has its watchdog on, with a bark after 27 s and a bite after 32 s, and turns it off when UEFI hands over. Our firmware turns it on again, so that a phone that hangs restarts by itself.
- The vectors of XNU need a thread. Before the first CPU has one, an exception only loops, so ram-log.patch gives that CPU vectors of its own until then.
- XNU replaces the tables of start.s before it can map anything. In between, TTBR0 has a table with the log and the screen alone.
- consdebug\_putc writes to the console and to PE\_kputc. Without a serial port that is the console again, and with one both of them write to the log in memory, so every character of a panic came twice. ram-log.patch fixes both.
- Before XNU has a serial port a panic is one line that begins with panic: and has no address of the caller. tools/boot\_log.py knows both forms.
- The linker of XNU aligns \_\_bss to 4 KiB only, whatever is in it. Page tables have to be in \_\_DATA\_CONST.
- Linux drops a log whose place of the next byte is above the number of bytes, so the number has to be written first.
- The drivers report the result of each step to their caller, and the supply table can tell which block may still be on.
- Firmware cannot print after it was left, so an earlier stage after the handoff starts a new boot in a log. Before the handoff DarwinBoot can return to the menu of the same boot.
- The firmware for the phone keeps its log in the console of ramoops at 0x82e60000, in the format of Linux, so Android can show it if the memory keeps its power during the restart. If it stops, the last line starts with MADRID: stopped and has the reason. tools/boot\_log.py reports it as the failure.
- The QEMU of tools/boot\_tools.py is built without pixman and has no command screendump. tools/stop\_test.py therefore reads the screen from the memory of the machine, at the place that DarwinBoot prints.

### Completion criteria {#diagnostics-completion}

- A failed boot on a phone shows its last stage and the reason.

### Current limits {#diagnostics-limits}

- No log of a real boot exists. The stages of the firmware and of XNU were found in QEMU only. Nobody has seen yet whether the screen of a phone refreshes, whether the secure firmware clears the mark for dumps, whether the watchdog restarts the phone, or whether our log outlives that. With the mark cleared the boot program initializes the memory in full, so the log may be lost, and the screen is the main way to see where a start stops.

### Next action {#diagnostics-next_action}

- Start the image without a kernel on a phone once its owner agreed \(B4\), and film the screen. The request has to say that possibly nothing can be seen, that the boot program may write to its partitions minidump or blackbox if the mark is not cleared, and that the phone can wait with a black screen.
- Read item 29 of docs/phone-tasks.md when the owner allows it. It names the kind of dump that Android asks for. Do not try the keys on the phone again.
- After a start of our image look at /sys/fs/pstore/console-ramoops-0 first, then at /data/vendor/diag.

### Evidence {#diagnostics-evidence}

- `source`: [Static reading of the official package OS4.0.37.0.XEOCNXM: configuration, command lines and modules of the stock kernel, its device tree, the init scripts of Android, and the code of bl31, xbl and the watchdog driver of UEFI that sets the kind of reset. Nothing was run.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/boot-log.md)
- `source`: [Static reading of the same package: what xbl, its dump program, UEFI, LinuxLoader and bl31 do with the mark for dumps, which regions the small dump saves, how the phone reads its keys at the start, and how hypsys\_vendor copies the log. Nothing was run. What follows for our image is inferred.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/boot-log.md)
- `source`: [Static reading of the same package: bl31 accepts the calls that read and write the mark and filters the value by its policy for dumps, 0 always passes. The hypervisor passes them on unchanged. The debug stage of bl31 does not depend on the mark and has its own switch. With the mark at 0 xbl initialises the memory in full, so the log may be lost. No program was found that sets the mark again before the next start, the code of the AOP was not fully resolved. Nothing was run.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/boot-log.md)
- `host`: [On macos-26-intel with QEMU 10.0.13 the kernel of that run, SHA-256 e8f306fbb38b70997236e2f9778c35b8b1a9671d05908834408a942703d11de6, passed K2 to K5, the steps of S4.1, S4 and S5, and 20 of 20 starts of tools/stop\_test.py, judged from the log in memory and from the letters on the screen. The run of dc539d6 before it had failed in this last step only, because the QEMU of tools/boot\_tools.py has no command for a picture of the screen. The tool now reads the picture from the memory of the machine.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53300985777/job/165069723173)
  Command: <code>python3 tools/stop_test.py KERNEL --report REPORT --firmware MADRID_QEMU.fd</code>. Revision: `427ea5c8ae438676359d7e76558c5f2be0090f48`.
- `host`: [Local run on Linux with QEMU 8.2.2, without a linked log. Of the prelinked kernel with SHA-256 9d69cfb6fa03a712f97dc476bd28273f3c2cce4e1c0c39728f07bf473eaf5199, 20 of 20 starts were judged as expected from the log in memory and from the letters in the picture, two of them without a place for the log and one that stopped in bsd\_init. Through MADRID\_PHONE.fd the same kernel wrote on the screen of tests/phone\_board.py to its last line, and the first lines of a panic stayed there.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/boot-log.md)
  Command: <code>python3 tools/stop_test.py KERNEL --report REPORT --firmware MADRID_QEMU.fd</code>. Revision: `31b04ca06dd594cd344eb9b92a9e1bf703701e40`.
- `host`: [On macos-26-intel with QEMU 10.0.13 the kernel of that run, SHA-256 ca4ff61de7e3f7ddbb616ff5c21b7ced9b146d45c0c642868f4f566cb9bfd12c, passed K2 to K5, the steps of S4.1, S4 and S5, and 17 of 17 starts of tools/stop\_test.py in 88 seconds.](https://github.com/JohnsonGee/UniXNU-madrid/actions/runs/53278543392/job/164995760620)
  Command: <code>python3 tools/stop_test.py KERNEL --report REPORT --firmware MADRID_QEMU.fd</code>. Revision: `31882d2c96b9e7c3e598c3c082ba731e715d85ff`.
- `host`: [Local run on Linux with QEMU 8.2.2, without a linked log. Of the prelinked kernel with SHA-256 f24e2328621461d0853894efff5afaaa462b9b30a532b18aeb5faaac05e60b14, 17 of 17 starts were judged by the log in memory alone as expected: stopped by an undefined instruction or a loop at 11 places from the first page tables to the first thread, with a clock of 1 GHz, with a log that was full, damaged or not there, and through a restart. Every line of the serial port was in the log.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/boot-log.md)
  Command: <code>python3 tools/stop_test.py KERNEL --report REPORT --firmware MADRID_QEMU.fd</code>. Revision: `31882d2c96b9e7c3e598c3c082ba731e715d85ff`.
- `host`: [Local run without a linked log: the same kernel started through MADRID\_PHONE.fd in the machine of tests/phone\_board.py. With the tree of the phone the log went from the first line of the firmware to the kernel, which then waited for an interrupt controller that QEMU has at another address. With the tree of the virtual board it went on to MdrPeripherals, and a panic had each character once. Linux 6.12 with the ramoops region of the phone showed both logs byte for byte in console-ramoops-0. A script that is not in the repository started the two machines and saved the memory.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/docs/boot-log.md)
  Command: <code>python3 tools/boot_log.py MEMORY</code>. Revision: `31882d2c96b9e7c3e598c3c082ba731e715d85ff`.
- `host`: [The file of the patch that writes the log was built for the host. It wrapped around, took writes of several threads, and read 20,000 damaged heads and 20,000 damaged device trees without an access out of bounds.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_ram_log.py)
  Command: <code>python3 tools/check.py ram_log stop_test</code>. Revision: `31882d2c96b9e7c3e598c3c082ba731e715d85ff`.
- `host`: [Boots that stop at each stage, repeat or are damaged are kept apart. Made-up identifiers in 17 forms do not reach the exported log or the summary. A made-up copy with the line that the stock system puts before the saved log is read in the right order.](https://github.com/JohnsonGee/UniXNU-madrid/blob/10be10a214e332ecc8c0cfcee117e7c71009325c/tests/test_boot_log.py)
  Command: <code>python3 tools/check.py boot_log</code>. Revision: `0db211780beff43cbbba8f0d06c3554ed405f111`.

</div>
