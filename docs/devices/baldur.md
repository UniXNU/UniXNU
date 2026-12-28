# Lenovo Legion Tab Y700 Gen 5 \(TB323FU / baldur, SM8850P\): iPadOS 27.0.1 bring-up merging y700g5-macos UEFI/storage with UniXNU-wuji iPadOS 27 support

[PiPiGaui/UniXNU-baldur](https://github.com/PiPiGaui/UniXNU-baldur)

<div v-pre>

Lenovo Legion Tab Y700 Gen 5 \(TB323FU / baldur, SM8850P, 16 GiB, 512 GB UFS\). The default build profile targets iPadOS 27.0.1. The tested macOS 27.3 profile has landscape multitouch, 8 CPUs, about 13 GiB usable RAM and a persistent 430 GiB Data volume. R57 unified touch and hotplug. R60 confirmed NativeMetal desktop operation in a one-boot trial, including 3840x2160 120 Hz extended desktop at 2x. Fast window motion still misses frames. Keep the fallback driver available.

Source record: [porting.toml](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/porting.toml), `1e6e12ea9a7d23b1be211c584243c379f7227b6f`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [usb](#usb) | `implemented` |
| [camera](#camera) | `implemented` |
| [video](#video) | `implemented` |
| [npu](#npu) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [cellular](#cellular) | `not-applicable` |

## Configuration {#configuration}

`host-verified`

Components: `SoftwareAES`, `XnuPrelink`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- The framework at 24d4779e28a6536f18d42bdcb1ea5ce8f5a09009 resolved both profiles. unixnu.lock pins XNU 12377.121.6 at ac9718fb1af618d5ce8678d0dc6e8a58f252216f.
- The TB323FU test unit reported ZUXOS 2.0.12.043. The upstream inventory and GPU firmware hashes describe 2.0.12.088. The platform has 16 GiB RAM, 512 GB UFS and a 1904 x 3040 dual-DSI LCD.

### Configuration {#configuration-configuration}

- Format 2 uses local feeds soc/sm8850 and package. The iPadOS profile sets 4096-byte CPU pages; starting with R156 the macOS 27.3 profile uses 16 KiB logical pages over 4 KiB hardware pages \(VM16K: ARM\_PGSHIFT=12, PAGE\_SHIFT=14, PAGE\_RATIO=4, prelink --page-size=16384, CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=n\).
- ipados-27.0.1-24A446 selects baldur\_ipados27\_defconfig and iPad17,3 \(J820AP\). Patches run in arch, SoC, OS and device order.
- macos-27.3-26C5035r selects baldur\_macos\_defconfig and Mac17,11 \(K114cAP\). The pre-OS device patches follow the architecture series. The OS series precedes patches/xnu/core/series.

### Procedure {#configuration-procedure}

- From the framework checkout, run unixnu status --json with -D ../UniXNU-baldur and each full --os profile. Compare the resolved component graph, kernel archives, page size, patch paths and target partition.
- Run python3 scripts/porting-record.py check --device ../UniXNU-baldur and repeat with --base origin/main on committed changes.

### Development findings {#configuration-findings}

- R177p \(records/2026-12-28-r177p.md\) 保留 R177o1 无线、内屏模式 3 和试验内核 12 秒唤醒。新增 baldur-a840-cx-init，位 0 配五路 AHB 超时，位 1 校准 CX 初值，实测策略 3。首页按功能列出验收版本和未覆盖范围。
- R177o1 \(records/2026-12-28-r177o1.md\) 只更新 Wi-Fi 驱动。保留原有自动加入设置、亮屏不启用省电、息屏动态省电 100 ms、内屏模式 3 和 12 秒定时唤醒。GPU 仍用 R177n。
- R177n \(records/2026-12-28-r177n.md\) Gen8.2 非上下文初始化 51 项，按管线展开 68 次写入。保留 PERF\_SET、SS3 0x0200c354、500 ms 轮询、12 秒定时唤醒和内屏模式 3。
- R177m \(records/2026-12-28-r177m.md\) A840 启动和恢复共用保护槽 0 至 52 和 63，恢复表改为 71/48/65，1748 字节。保留 PERF\_SET、SS3 0x0200c354、500 ms 轮询和 12 秒唤醒。
- R177l \(records/2026-12-28-r177l.md\) 默认在 ADSP 接管后撤掉独立 LP0 启动请求，baldur-adsp-lp0-release=0 可回退。SS3 0x0200c354、500 ms 轮询、12 秒唤醒与自动供电保持。
- R177k \(records/2026-12-28-r177k.md\) 保持 SS3 0x0200c354、500 ms 轮询和 12 秒定时唤醒。内屏 165 Hz 档、模式 3、空闲调频和自动供电开启。XNU 0027 仅清理普通应用注销后留下的本次待应答项。
- R177j \(records/2026-12-28-r177j.md\) 睡眠通知改为内核优先级，移除结构地址作为异步应答的误用。仍启用 SS3 0x0200c354、500 ms 轮询、12 秒唤醒。内屏 165 Hz 档、模式 3，空闲调频开启。
- R177i \(records/2026-12-28-r177i.md\) 内屏 165 Hz、模式 3。新增 hw.baldur\_gpu\_idle\_filter 默认 1，0 恢复原策略。交互和内存自动调频保持 1，睡眠恢复 SS3 0x0200c354、500 ms 轮询。
- R177h2 \(records/2026-12-28-r177h2.md\) 内屏模式 3，165 Hz，CPU 调频模式 3。SS3 0x0200c354 与 500 ms 轮询不变。息屏时为视频初始化短暂申请 CPU 下限。
- R177g \(records/2026-12-28-r177g.md\) 启动时置 LPASS sleepstate 第 12 位，系统休眠清位、恢复置位。保持内屏模式 3、SS3 0x0200c354 和 500 毫秒轮询。
- R177f \(records/2026-12-28-r177f.md\) A840 最低带宽继承 gmu-init 策略，可用 baldur-a840-minbw=0 关闭。保持平台睡眠 0x0200c354、500 毫秒轮询和内屏模式 3。
- R177e \(records/2026-12-28-r177e.md\) 内屏模式 3，平台休眠默认 0x0200c354、500 毫秒输入轮询和 12 秒定时唤醒。2000 毫秒对照后恢复默认。
- R177d \(records/2026-12-28-r177d.md\) R177d 启动镜像配合 R177c 已安装应用，默认内屏模式 3，休眠 0x0200c354、500 毫秒轮询、12 秒唤醒。
- R177c \(records/2026-12-28-r177c.md\) 安装 Baldur AV1.app 和 baldur-av1-deps，应用注册为 MP4 备选播放器，未改默认。沿用 R177b 内核。
- R177b \(records/2026-12-28-r177b.md\) 新增 hw.baldur\_sleep\_proxy 和 hw.baldur\_sleep\_poll\_ms，范围 50 至 2000 毫秒。复测恢复 500 毫秒、12 秒定时、0x0200c354。
- R177a \(records/2026-12-28-r177a.md\) 新增只读 hw.baldur\_sleep\_subsystems 和 hw.baldur\_sleep\_votes。测试后恢复 0x0200c354、12 秒和自动管理。
- R177 \(records/2026-12-28-r177.md\) 新增只读 hw.baldur\_sleep\_residency。开机使用 0x0200c354 和 12 秒定时，测试后已还原。
- R176z \(records/2026-12-28-r176z.md\) GMU 初始化策略 1 与固件 0x50030021 启用共享寄存器页，开机仍用 200 MHz。
- R176y \(records/2026-12-28-r176y.md\) hw.baldur\_gpu\_ifpc 的 11、12、13 分别用于持续 475 MHz、恢复 200 MHz、测试 HFI 和 PERF。开机保留 200 MHz。
- R176x \(records/2026-12-28-r176x.md\) hw.baldur\_gpu\_ifpc 增加单次测频、PLL0 锁定和 475 MHz 切换三种操作，保留开机 200 MHz 配置。
- R176w1 \(records/2026-12-28-r176w1.md\) 开启 hw.baldur\_vm\_wake\_irq，允许独立关闭唤醒中断。--poll 也停用管理队列中断。BusyBox 默认 HIGH\_RES\_TIMERS=1，普通 Linux.Image 默认配置不变。
- R176v2 \(records/2026-12-28-r176v2.md\) 新增 S5KJNS 13 至 21 分阶段测试与 baldur-cam --rear，保留两种前摄请求格式。不开启自动采集。
- R176u1 \(records/2026-12-28-r176u1.md\) 对齐高通 Gen8 非零 GX 行的依赖保留位。新增 HFI 启动表和 TCS 槽回读。维持原有持电策略，不改变 PLL 和运行时限频。
- R176t \(records/2026-12-27-r176t.md\) 原厂 Gunyah Linux 来宾增加可选 --smp，默认单核。物理 EL2 仍属 Gunyah。平板装入配套 baldur-vm，保留原镜像。
- R176s \(records/2026-12-27-r176s.md\) 可选 baldur-av1-deps 已装到 /Library/UniXNU，单参数仅检查。未改系统默认处理方式，继续用 R176r 内核。
- R176r \(records/2026-12-27-r176r.md\) 解码顺序 AV1 完成请求允许帧自然返回 80 ms，保留参考帧至空闲一秒或显式关闭、资源回收。新增 av1fin 统计。
- R176q1 \(records/2026-12-27-r176q1.md\) 新增 hw.baldur\_vm\_pool，默认 1，写 0 释放并禁用。baldur-vm --linux-cmd 通过可选 BusyBox 镜像执行来宾任务。
- R176p1 \(records/2026-12-27-r176p1.md\) 新增 hw.baldur\_vm\_linux 与 baldur-vm --linux，单核共享来宾，从 0x80200000 进入 arm64 Image。保持既有任务接口。
- R176o \(records/2026-12-27-r176o.md\) baldur-a840-gmu-init=1 在启用硬件门控时使用 Gen8.2 常开域模式 02220000。默认 IFPC 保持供电。
- R176n \(records/2026-12-27-r176n.md\) GPUCC 初始化独立请求八路 bit 0。hw.baldur\_gpu\_ifpc\_diag 分别报告启动前、启动后和运行时使能与 CLK\_OFF。日用 GPU 保持供电。
- R176m \(records/2026-12-27-r176m.md\) FreeRTOS 构建支持 flat 或 cached、1 至 128 块。平板安装 8 块 cached。沿用原 XNU 和启动器，未修改启动参数。
- R176l \(records/2026-12-27-r176l.md\) 沿用 R176k 和 R176k1，未改变启动或视频开关。baldur-av1-probe 强制硬解，按格式查询结果复用或重建会话。
- R176k1 \(records/2026-12-27-r176k1.md\) hw.baldur\_gpu\_ifpc=7 仅在息屏空闲且持有 PERF 时对照恢复表。hw.baldur\_ifpc\_trace 分别展示前次与当前窗口。日用仍为 0。
- R176j \(records/2026-12-27-r176j.md\) baldur-vm --rtos 选择带 BRT1 标记的可信 EL1 来宾系统，与普通 EL0 和 --paged 分开。默认程序入口和内核启动参数不变。
- R176i \(records/2026-12-27-r176i.md\) 试验内核启用 baldur-a840-gmu-init=1，保留 IFPC 持电默认值。前摄新增可选 --frames 2..900，原接口仍为 32 帧。
- R176h \(records/2026-12-27-r176h.md\) 息屏调用期间提高 CPU 最低请求档，--no-floor 可做对照。hw.baldur\_cam\_yuy2 由用户程序显式启动，只产生 GC08A8 内部彩条。
- R176g \(records/2026-12-27-r176g.md\) 休眠试验内核默认 baldur-a840-sleep-bw0=1。CLI 识别固定两段 ELF，自动打开来宾分页。
- R176f \(records/2026-12-27-r176f.md\) 使用 Gunyah 信息区 RX INTID，注册失败时沿用原定时重试。baldur-vm --poll 仅对本次调用选择旧路径。
- R176e \(records/2026-12-27-r176e.md\) baldur-vm 增加 --paged，默认保持平坦程序兼容。hw.baldur\_gpu\_ifpc=6 仅在闲置息屏窗口试一次 GX 流量握手。
- R176d \(records/2026-12-27-r176d.md\) 新增 hw.baldur\_vm\_run 二进制请求和返回接口。串行使用既有 Gunyah RM 通道，旧 hw.baldur\_rm\_probe 仍只接受 1 至 7。
- R176c1 \(records/2026-12-27-r176c1.md\) 增加 hw.baldur\_cam\_probe=12 逐帧 YUY2 和 hw.baldur\_gpu\_ifpc=5 持电主机刷新。开机不启动相机，GPU 仍默认持电。
- R176b \(records/2026-12-27-r176b.md\) 新增 hw.baldur\_rm\_probe=7 及 hw.baldur\_cam\_probe=9/10/11。均为按需测试，不改变启动默认值。
- R176a1 \(records/2026-12-27-r176a1.md\) 新增 hw.baldur\_cam\_probe=8，在 R175y 内置彩条模式上连续排队，原模式 6、7 保留。默认不开启相机。
- R176 \(records/2026-12-27-r176.md\) hw.baldur\_rm\_probe 增加模式 6，固定 EL0 运算、EL1 同步异常及虚拟定时器，模式 5 旧负载复测通过。
- R175z1 \(records/2026-12-27-r175z1.md\) 新增 hw.baldur\_rm\_probe 模式 3 至 5。通过共享、初始化和内置来宾执行检查。原厂引导链、系统框架和默认 GPU 持电策略均不变。
- R175y \(records/2026-12-27-r175y.md\) Explicit hw.baldur\_cam\_probe=6 maps two idle buffers. Mode 7 also checks GC08A8 internal colour bars. No stream on boot and no frame export.
- R175x \(records/2026-12-27-r175x.md\) hw.baldur\_rm\_probe=1 asks for the current VMID. Mode 2 also allocates and returns one dynamic ID. Both require an explicit request. No device tree, boot firmware or GPU policy change.
- R175w \(records/2026-12-27-r175w.md\) No boot firmware or device-tree changes. hw.baldur\_hypervisor is a read-only operation. Camera modes 4 and 5 are explicit one-shot requests. No sensor streaming or DMA on boot.
- R175v \(records/2026-12-27-r175v.md\) The new camera probe is opt-in only through hw.baldur\_cam\_probe=3. No legacy camera boot arguments. Display standby mode 3 and explicit 12 s SS3 trial retained.
- R175u \(records/2026-12-27-r175u.md\) Only BALDUR\_SLEEP\_TRIAL=1 starts with platform-sleep=1 and PSCI 0x0200c354 for explicit sleep with a 12 s timer. The boot used IRQ mode 2, dynamic GPU clocks, pinned power, display mode 3 and R175r NPU services.
- R175t \(records/2026-12-27-r175t.md\) BALDUR\_GPU\_TRIAL=1 selects fixed performance level 1 and bandwidth index 1 with polling only. R175t4 omits this flag, keeps BALDUR\_SLEEP\_TRIAL=1 and restores the WFI default, 12 s wake timer, display mode 3 and R175r services.
- R175s \(records/2026-12-27-r175s.md\) BALDUR\_SLEEP\_TRIAL=1 selects explicit platform sleep with a 12 s wake timer, noidle=1, darkwake=4097 and the A840 memnoc vote. Normal build defaults are unchanged. Final TB323FU trial runs R175s4 with VM16K and the R175r inference services.
- R175r \(records/2026-12-27-r175r.md\) R175p kernel with R175r five-second daemon and eight-worker HTP skel. No change to display policy or boot image.
- R175q \(records/2026-12-27-r175q.md\) User-space v81 skel update on R175p. BALDUR\_GGML\_STREAM=0 selects per-vector submission. Unchanged five-second ANE idle policy and kernel.
- R175p \(records/2026-12-27-r175p.md\) Installed R175p on boot\_b only. Verified 16 KiB pages, UUID and mode 3. Kept the R175m five-second idle release service and R175n eight-worker skel. Automatic memory and scheduling policies restored.
- R175o \(records/2026-12-27-r175o.md\) The new --hexagon build selects upstream ggml-hexagon scheduling with a synchronous Darwin transport and no CPU mul\_mat hook. Unchanged R175m kernel and R175n v81 skel. Disable KV offload in simple and bench.
- R175n \(records/2026-12-27-r175n.md\) User-space update on R175m with v81 eight-worker skel, 5 s service idle release. Kept stock MLModel and kernel unchanged. Independent llama.cpp CPU backend has an opt-in FastRPC callback.
- R175m \(records/2026-12-27-r175m.md\) VM16K with the R175m kernel, v81 eight-worker skel, 750 us sparse listener, five-second idle release, automatic scheduler, automatic MEMLAT, scratch depth 4, scratch remapping on, internal 165 Hz and standby mode 3.
- R175l \(records/2026-12-27-r175l.md\) R175l VM16K, stock MLModel, unchanged R175j daemon and R175i skel, five-second idle release, baldur\_ane\_scratch\_depth=4 and internal mode 3.
- R175j \(records/2026-12-27-r175j.md\) R175j VM16K with daemon 2fc263ea and skel c1d838df uses the v3 mapping with an optional hot mailbox. The installed service releases HTP after five seconds.
- R175i \(records/2026-12-27-r175i.md\) Y700 uses the unchanged R175h VM16K kernel, daemon 66c47c8b, v81 skel c1d838df, libcdsprpc 1e82439c and five-second release. The optional session adapter works with the compiled CoreML model.
- R175h \(records/2026-12-27-r175h.md\) VM16K Y700 booted R175h on the internal display with daemon 10fb2ae1, v81 skel c09f6a71, libcdsprpc 1e82439c and five-second idle release.
- R175g \(records/2026-12-27-r175g.md\) Booted VM16K R175g with libcdsprpc 1e82439c, daemon c9544e47, skel 7dc77541 and five-second idle release on the internal panel.
- R175f \(records/2026-12-27-r175f.md\) Booted R175e and R175f on the internal panel with VM16K, default standby mode 3 and five-second ANE idle release.
- R175d \(records/2026-12-27-r175d.md\) Retained the R175b kernel. Installed daemon 4da92c02 and v81 skel c452a30f with eight workers and optional op discovery. Automatic release after five seconds returned maps to zero.
- R175c \(records/2026-12-27-r175c.md\) R175b kernel unchanged. Installed daemon 5b0dae00 and v81 skel c4d89059 report eight HVX workers, automating session release at five idle seconds.
- R175b \(records/2026-12-27-r175b.md\) VM16K boot\_b UUID 91BA4166-9737-3A6C-BA10-E3919A3199F7 and AVB2 with three properties and a 2368-byte VBMeta. The installed daemon opts into CDSP and ANE with a 60 s request timeout and releases the HTP after 5 s idle.
- R175a \(userspace zero-reboot milestone on live R173k kernel kern.uuid 69750F20-CDEF-33D3-9724-11B45BFE010F, baldur-aned SHA 0d66c1b4, libbaldur\_htp\_skel.so SHA 81e11c96, ASan/UBSan check\_baldur\_mil\_parser + test\_baldur\_mil\_lowering PASS\): tests real 3B LLM \(anemll-Meta-Llama-3.2-3B-ctx512\_0.1.1, 2.58 GB\) via stock macOS 27.3 CoreML.framework -&gt; baldur-aned -&gt; SM8850P Hexagon HTP v81 silicon and catches/fixes a critical HVX-128B FP32 reduction hardware bug in package/BaldurHTP/kernels.c:97 \(for\(int r=64; r; r&gt;&gt;=1\) rotated 32-bit floats by 2 and 1 bytes, corrupting real weights to +/-65504.0; fixed to r&gt;=4 and relinked with Hexagon QuRT ELF ABI flags -z max-page-size=0x1000 --no-rosegment -z norelro -z separate-loadable-segments --hash-style=sysv\). Adds U4/I4 compact LUT4 \(constexpr\_lut\_to\_dense\), multi-function/state/inline-scalar/slice\_mask/ReduceMax/Tile MIL support, FAST DISK LOAD \(752 MiB weights1.bin in \~0.2 s\), N-tiled &lt;=48 MiB zero-copy DMA GEMM, and batched multi-head Matmul. Live TB323FU verification: 3B lm\_head \(752 MiB, 8x \[16032,3072\] 1x1 Conv, 128,256 vocab\) executes 100% on Hexagon HTP v81 silicon \(ran\_on\_htp=1, 0 CPU fallback, hot cache reload 186.1 ms, single-worker 967.94 ms vs 8-core CPU 725.78 ms, OUT\[0..3\] match FP32 truth to &lt;=0.0001-0.0002 / 1 ULP FP16; ok=112 fail=0 gfsr=0x0 sio=1581/0\); 14-layer chunk01 passes VALIDATE\(0x11\) on all 1012/1159 FP16 ops incl. 98 LUT4 projections. Isolates final 3B CoreML E2E pieces \(8.09 MiB E5RT output IOSurface stride/offset + multiprocedure/ane\_mil\_model multi-func dispatch\) and root-causes two R175 kernel fixes \(BaldurDpu13.cpp Stage 1D wake 0x29/VID\_EN flicker mitigated live with standby\_mode=0, and BaldurCdspPas.cpp session\_close initHandle UAF mitigated live with --idle-release 0\). See records/2026-12-27-r175a.md.
- R174 \(userspace zero-reboot upgrade on live R173k kernel kern.uuid 69750F20-CDEF-33D3-9724-11B45BFE010F, baldur-aned SHA 3a6446f6, ASan/UBSan check\_baldur\_mil\_parser + test\_baldur\_mil\_lowering PASS\): achieves full unmodified stock macOS 27.3 CoreML.framework \(MLComputePlan + E5RT + MLModel\) hardware execution on SM8850P Hexagon HTP v81 silicon with zero CPU fallbacks. Implements \_ANEVirtualClient Selector 0x11 validateNetworkCreate \(2040 B binary struct -&gt; NSPropertyListBinaryFormat\_v1\_0 echoing vreq.version and per-milId support\), E5RT MIL parsing \(program 1.0..1.4, tensor\_buffer strides, main\_ane, arbitrary .bin weight names, synthetic const producers for inline constants, stride preservation in planLayout\), h16g/h16c board=0x110 identity, JSON modelAttributes writeback \(ANEFModelDescription + NetworkStatusList\), E5RT cache-hit reuse \(cmd=5/cmd=2\), zero-copy rpcmem\_alloc SMMU DMA buffers \(&gt;64 KiB up to 64 MiB\) + HTP ReLU/SiLU/GELU/Add/Mul dispatch, /Library/LaunchDaemons/com.baldur.aned.plist auto-start, and 5.0 s idle CDSP session release for seamless dual-track libcdsprpc.dylib coexistence. Live TB323FU verification on Xcode-compiled 3-layer FP16 MLP+ReLU TestMlp256.mlmodelc \(\[64,256\]-&gt;256-&gt;256-&gt;128\): MLComputePlan selects preferredComputeDevice=&lt;MLNeuralEngineComputeDevice&gt; on all 5 ops, cold compile + hot cache-hit \(zero recompile\) both verify 8192/8192 outputs max\_abs\_err=0.000000 \(avg 32.678-33.177 ms vs 81.072 ms pre-DMA, 0 CPU fallbacks, ran\_on\_htp=1\); baldur-ane-e2e and baldur-hvx-bench \(8.969 ms, 8192/8192 0.000000 err\) pass; standalone htp-smoke passes before and after idle release alongside running com.baldur.aned with seamless CoreML HTP re-acquisition \(260/260 FastRPC ok, 0 SMMU faults, sio=5990/0\). See records/2026-12-27-r174.md.
- R173 \(R173f -&gt; R173h -&gt; R173i -&gt; R173j -&gt; R173k\) adds build-baldur-cdsp.py / libBaldurCdsp.a to board.toml and configs/baldur\_macos\*\_defconfig, passes all 6 host ASan/UBSan suites plus W01/W04 disassembly/section gates, and deploys online via boot\_b double-readback to TB323FU \(runtime kern.uuid 69750F20-CDEF-33D3-9724-11B45BFE010F, live kernel.macho SHA a517b21e, 3-prop AVB2 VBMeta 2368 B, boot-r173k.img SHA 30a0e389, UNXNFAT1 margin 267352 B, VM16K\): achieves first live cold-boot and zero-copy HVX-128B execution on Qualcomm SM8850P Hexagon HTP v81 NPU \(cdsp-smoke arch=0x8081 hvx128=8 vtcmPage=8388608 4 MiB SMMU DMA rw\_ok=1; htp-smoke ABI=1 arch=81 HVX=128 xor\_smoke PASS 64B via 0.38 ms zero-copy FASTRPC\_MAP\_FD apps\_std sub=36; dual-track libcdsprpc.dylib preserved for native LLM NPU\), and routes stock macOS AppleNeuralEngine.framework -&gt; AppleVirtIONeuralEngineDevice -&gt; baldur-aned directly onto real Hexagon HTP v81 HVX silicon \(baldur-ane-e2e 4x4 FP16 MIL Linear y=\[3,5,7,9\] ran\_on\_htp=1; baldur-hvx-bench \[64x128\]x\[128x128\] FP16 HVX-128B GEMM 8192/8192 outputs max\_abs\_err=0.000000 avg\_latency=9.717 ms across 11/11 runs ran\_on\_htp=1; CoreML MLModel smoke passes with Selector 0x11 validateNetworkCreate queued for R174\). A post-R173k &gt;4 KiB OOL structureOutputDescriptorSize fix in BaldurVirtAne.cpp is also compile-verified in full VM16K kernel \(kernel.macho SHA f07f260e, W01/W04 GREEN\) while live baldur-aned 615f7345 uses 4 KiB chunks. See records/2026-12-27-r173.md.
- R172 / R172b / R172c deployed online via boot\_b double-readback and device-verified on TB323FU \(runtime kern.uuid 1AF79F24-A7A4-35CD-9EE1-2CD310A0BB2F, kernel.macho SHA eba83888, 3-prop AVB2 VBMeta 2368 B, boot-r172c.img SHA 810d8ad9, UNXNFAT1 margin 302639 B, check-baldur-r151.py 10/10 + check-baldur-pon.py + all standalone ASan/UBSan suites PASS\): fixes early boot alignment fault from ARM64 \_bzero dc zva on kIOMapWriteCombineCache 0xD0070000 \(replaced with volatile uint64\_t zero loop + dsb sy\), promotes true hardware SM8850P dual-DSI Stage 1D standby to boot default \(hw.baldur\_disp\_standby\_mode=3: 7/7 live sleep/wake cycles across R172b+R172c, 28/28 LP DCS 0x28/0x10/0x11/0x29 commands, 5/5 9-branch DISP\_CC clock-gate cycles gated=0x8ff run=0 misc=0x10, Patch 0065 LPM 60-&gt;120-&gt;sleep-&gt;60-&gt;165 Hz guard ur=0/0, fsr=400 0 SMMU faults, Wi-Fi wake ping 0% loss\), fixes boot-time 7-core PSCI C4 0xFE default \(324,047/324,047 zero-error C4 cycles across CPU 1..7\), lands native macOS system sleep Phase 1 \(0024-baldur-platform-sleep.patch + ArmCpuSleep + BaldurSleep: notifier=1 pon\_apid=465 hall=1, platform-sleep=0 default\), and arms Adreno 840 GMU IFPC infrastructure at boot \(boot=1 pwrup=1 HFI ACKed, safely pinned ON hw.baldur\_gpu\_ifpc=0 while live GX-collapse panic is queued for USB CDC PC/ESR capture in R173\). See records/2026-12-27-r172.md.
- R171 deployed online via boot\_b double-readback and device-verified on TB323FU \(runtime kern.uuid DFE8DE24-FA87-3A45-A273-F2779449BF74, kernel.macho SHA 31cb68c7, 3-prop AVB2 VBMeta 2368 B, boot-r171.img SHA 77a9469c, UNXNFAT1 margin 316883 B, baldur-powerd SHA 676b5fb0, baldur-rotate SHA bc8dac96, all 6 host ASan/UBSan suites PASS including Test \#7 bypass SoC threshold\): follows overnight powerlog forensics \(-69% over 10h05m, mediaanalysisd 13.33 core-hours with GPU=0.0s\) by adding hw.baldur\_pd\_min\_pct=50 normal fast charge below 50% \(live-verified 55% holding vs min\_pct=60 -&gt; fcc\_ua=4310000\), screen-off 30 Hz DFPS \(vt=13600, ur=0/0, LPM 60-&gt;30-&gt;60-&gt;165 Hz round-trip verified\), GPU screen-off bw=0 \(0 KBps, vote\_errors=0\), UFS Auto-Hibern8 screen-off hook, dynamic Wi-Fi 802.11 PS on screen-off \(nw\_wifi\_set\_ps exported, 0% wake ping loss\), BT LE scan clamp, 0 Hz event-driven Touch + QUP4 clk gate, SoCCP 200 ms / USB 1 Hz / Audio 30 s sleep relaxation, AGXAccelerator sandbox + vmm-hide grant for mediaanalysisd/photoanalysisd/Photos, zero-CPU hw.baldur\_pm\_wait + baldur-powerd battery screen-off hog freezer \(20 s grace, crash/orphan-safe\), pmset -b tcpkeepalive 0, C4 default mask promoted to 0xFE \(CPU 1..7, c4Init local override fixed in ArmCpu.cpp\), and read-only Stage 1B hw.baldur\_disp\_standby\_audit census for R172 true hardware sleep. See records/2026-12-27-r171.md.
- R170 / R170b deployed online via boot\_b double-readback and device-verified on TB323FU \(R170 UUID 92DB4434, boot SHA c00e2ab0, margin 317925 B; R170b runtime kern.uuid 40D5AD8E-A3B5-3ACB-BE15-A83E4F6EA3D2, kernel.macho SHA 6f35fde4, 3-prop AVB2 VBMeta 2368 B, boot-r170b.img SHA e46a3c62, UNXNFAT1 margin 317906 B, /Library/UniXNU/baldur-powerd SHA d0f5ac0a, all 6 host ASan/UBSan suites PASS\): adds hardware soft poweroff via PSCI\_SYSTEM\_OFF 0x84000008 \(hw.baldur\_poweroff\_ready=1, ArmCpu.BaldurBootPowerOffReady=1, rollback baldur-poweroff=0\), fixes Apple Menu -&gt; Sleep / pmset sleepnow via 0023-baldur-demand-sleep-hook.patch in IOPMrootDomain::privateSleepSystem\(\) + zero-CPU baldur-powerd \(pmset sleepnow exit\_code=0, sleep\_req=258, non-blocking sysctl -a read\), adds power-button short-tap lock+sleep \(&lt;1.3 s\) / long-press shutdown dialog \(&gt;=1.3 s\) state machine \(baldur-pwr-btn=1\), adds deep screen-off idle saving \(auto 165-&gt;60 Hz DFPS with glitch-free 165 Hz wake restore ur=0/0, auto Prime CPU6/7 PSCI C4 mask=0xc0 verified 89,811+ cycles errors=0, CPU OPP0 384/768 MHz at 1000 ms poll, GPU 160 MHz / 500 ms quiet tick, MEMLAT floor=0 DDR 547/LLCC 282 MHz, USB 40 Hz, Touch 100 ms / Buttons 50 ms, Battery 30 s powerd throttle, Wave64 \#58 standby wait fix\), and wires true Low Power Mode \(kern.unixnu\_power\_mode=1: baldur-powerd auto 165&lt;-&gt;60 Hz ur=0/0, CPU 50%/65% hard caps live-verified 1901/2746/3648 MHz, GPU &lt;=646 MHz + paired BW, dynamic DDR, auto C4 ON\). Physical power-button press and shutdown -h now cut await user hands-on check. See records/2026-12-27-r170.md.
- R169 / R169b deployed online via boot\_b double-readback and device-verified on TB323FU \(R169 UUID 9E87900D, boot SHA 5dd67e73, margin 316103 B; R169b UUID B050B589-7820-39D2-A507-DB28C03D7B17, kernel.macho SHA 8a1eeb19, 3-prop AVB2 VBMeta 2368 B, boot-r169b.img SHA 806aa670, UNXNFAT1 margin 316658 B, BaldurNativeMetal.bundle SHA ee2883fc, baldur-rotate SHA 2a8021a9, all 6 host ASan/UBSan suites PASS\): cures R168b Minecraft 1.21.4 mouse-drift/freeze/background-flicker across NativeMetal V2 \(baldur-r169-gl-a840.patch: A840 GMEM post-CCU\_INVALIDATE\_DEPTH WFI, GL queue depth=2 cap, NMV2GLDrawable SharedEvent GPU-fence sync, CA 165 Hz allow\) and kernel \(cursor PFN frame-fence + async DPU presentation IOWorkLoop + 1-reg OUT\_XY fast path, hw.baldur\_gpu\_pace=1 weighted R/W/N admission capping max\_ahead=0..1, USB usb-ir-mode=2 500 us/1 ms phase-locked + SPI165 IRQ wake, hw.baldur\_memlat\_auto=1 auto-boosting DDR 5333 / LLCC 1350 MHz on load, 0022-baldur-edge-default-prime.patch raising AC DEFAULT QoS Prime residency 0%-&gt;81.2%, hw.baldur\_gpu\_tj\_step=1 smooth 115..120 C GPU ladder with 300 ms TSENS5 ADC transient guard, baldur-audio-curve=1 +2.25 dB mid-volume fix + non-blocking audio wake, BT tb-bt-mask=2, Wi-Fi wifi-rxtap/gTxOwned\). Live Minecraft cut baldur-rotate latency 13.87/29.24 ms -&gt; 1.10-1.84 ms avg / 1.76-2.35 ms max \(7.5x-12.7x, 11040 frames 0 fail, max\_depth=2, max\_ahead=0..1, head16=0, head48=0, fast=14/21\); Metal 512 MiB copy bandwidth jumped 63.06 -&gt; 71.68 GB/s \(+13.7%\), FP16 FMA 3649.02 GFLOP/s, panel-window 165.01 Hz \(p50=6.00 ms, max=7.49 ms, 1% low 140.22 FPS, late=0, over16\_7ms=0\). See records/2026-12-27-r169.md.
- R168b deployed on TB323FU \(UUID 77AF2A67-A124-3F16-BC59-882F7AE20D44, boot SHA 1ba19edb, UNXNFAT1 margin 329101 B\): enables OpenGL surface broker + large pageable BO fallback \(clearing Minecraft 1.21.4 white screen\), ships manual-summon BaldurTouchKeyboard.app, records Cinebench 2026 MC 1997.72 and Geekbench 6.4.0 16/16 CPU + 11/11 Metal completion \(deferred upload/awake re-run to R169+\), isolates GravityMark 1.89 ICB intrinsic gap, and captures the 5 live Minecraft cursor/freeze/flicker root causes resolved in R169. See records/2026-12-27-r168b.md.
- R167 deployed online via boot\_b double-readback and device-verified on TB323FU \(runtime kern.uuid 7BE13F4C-7FB9-34E0-896F-97D9C47ED3C3, kernel.macho SHA 5729336d, 3-prop AVB2 VBMeta 2368 B, boot-r167.img SHA ad92f7e9, UNXNFAT1 margin 341343 B, all 8 host ASan/UBSan suites PASS\): brings up Qualcomm CPUCP SCMI MEMLAT \(11/11 monitors valid=0x7ff, 0 background polling, DDR up to 5333 MHz / LLCC 1350 MHz, cutting 64 MiB DRAM pointer-chase latency -48.7% from 395.12 ns -&gt; 202.52 ns at floor=1; notes DDR\_QOS\_MOBILE bad=0x780 under load for R168\), implements VideoToolbox dcap/,dca v6 capability RPC \(dcap12 ok12:f0, VTCopyHEVCDecoderCapabilitiesDictionary Profiles 1/2 L153 + AV1 Profile 0 L13, AVURLAsset hvc1.\* 0-&gt;1\) and Iris VPU 4.0 VP9 8/10-bit hardware decode \(300/300 frames across H.264/HEVC-8/HEVC-10/VP9-8 314 FPS/VP9-10 P010 with 0 errors; AV1 hits HFI 0x4000003 port=1 for R168\), adds 0021-baldur-c4.patch opt-in per-core PSCI C4 retention \(0x00000004, PAC \#0xba5 verified, live c6=1393/1392 c7=2733/2732 errors=0\) + hw.baldur\_cpufreq\_diag, adds TouchBurst post-lift peak telemetry and GPU drag class=2/3 split while preserving 165.00 FPS panel-rate \(ur=0/0\). See records/2026-12-26-r167.md.
- R166 deployed online via boot\_b double-readback and device-verified on TB323FU \(runtime kern.uuid 63AFD267-3412-39DD-BDD3-9E235265CF1F, kernel.macho SHA 5465cffa, 3-prop AVB2 VBMeta 2368 B, boot-r166.img SHA 732f290a, UNXNFAT1 margin 348923 B, all 8 host ASan/UBSan suites PASS\): replaces R165 41.67 Hz GPIO level polling with SM8850P TLMM GPIO 158 rising-edge RAW hardware latch \(orig\_cfg=0x00000742-&gt;int\_cfg=0x00000756, INTR\_ENABLE=0, ACK-before-SPI, 250 us active wakeup, BatchInterval=0; live drag recorded edge\_cnt=3493 / edge\_low=3185 = 91.2% previously missed pulses, hid=3192 / unique=3178 = 99.6%, spi\_us=91-100, hid\_us=29, 0 errors; user confirmed single-finger dragging smooth\), auto-enables Iris VPU 4.0 + kern.vt\_paravirt=2 at boot before userspace with shared Apps-SMMU ownership + idle IOLockSleep + active-decode EBUSY warm-probe interlock \(240/240 frames H.264/HEVC-8/HEVC-10 P010 0 errors, READY+DEC\_EXACT, AVURLAsset av01=1, Safari HEVC gap isolated to VTCopyHEVCDecoderCapabilitiesDictionary missing SupportedProfiles/PerProfileSupport\), adds hw.baldur\_drag stage telemetry + BALDUR\_ROTATE\_TRACE=stages while preserving 164.96-165.05 FPS \(600/600 &lt;7 ms, ur=0/0\) and 0xAF000000 warm-reboot survival \(prev=heartbeat seq=6739\). See records/2026-12-26-r166.md.
- R165 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID 11800CA6-FB67-39C4-A44B-27D0F02FD8BB, 3-prop AVB2 VBMeta 2368 B, SHA 2de7771a, kernel.macho SHA 834bc9dd, UNXNFAT1 margin 359167 B, all 8 host ASan/UBSan suites PASS\): boots built-in CSOT dual-DSI panel directly into true fixed 165 Hz via stock fixed-clock \(1.30049 GHz\) dfps\_custom timing \(ABL census cal=1 bad=0x0 W=254 D=159, live 165.007 Hz, ur=0/0, rb=0, optional baldur-promotion=1 OFF by default\), exposes 5 discrete refresh rates \(165/144/120/90/60 Hz\) in macOS System Settings -&gt; Displays via IOMobileFramebufferLegacy TimingElements + 256B DisplayID 2.0 Type VII EDID \(live CGDisplaySetDisplayMode 5/5 err=0 across 165-&gt;144-&gt;120-&gt;90-&gt;60-&gt;165 Hz with zero blanking or WindowServer restart\), enables dynamic hw\_pace=1 + AC awake GPU interactive floor + display/touch preboost \(check151 panel-rate 165.00-165.01 FPS across two-fixed/two-moving/base-restored, 600/600 swaps &lt;7 ms, swap 4.77 ms, rotate max 1.15 ms -90.1%, late=0, over16\_7ms=0, sleep/wake 165 Hz intact\), and verifies 0xAF000000 flight recorder survives warm reboot \(prev=heartbeat seq=3764\). See records/2026-12-26-r165.md.
- R164 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID 30ADEF77-07ED-327E-95E2-58870675E572, 3-prop AVB2 VBMeta 2368 B, SHA 5b61a14e, kernel.macho SHA 68543ec9, UNXNFAT1 margin 369345 B, all 8 host ASan/UBSan suites PASS\): enables Adreno 840 18 MiB GMEM system-wide in BaldurNativeMetal.bundle \(SHA 11502e95, BALDUR\_A840\_DISABLE\_GMEM rollback; ABBA rt-panel 3040x1904 1.47x host / 1.52x GPU, 4K 1.54x/1.59x, textures12-100 1.94x GPU, 0 mismatches\), achieves first live macOS 27.3 VideoToolbox zero-copy multi-session hardware decode on Qualcomm Iris VPU 4.0 \(240/240 frames, 0 drops, 0 errors across H.264 1080p 420v, HEVC 8-bit 1080p 420v, HEVC 10-bit P010 1080p x420, and H.264 repeat; vt=st2/s4/in240/out240/err0\(0:0\)/m4:4:240:240/me0\(0x0\)\), adds R11 Wi-Fi RX BPF \(tcpdump -Q in 4/4 ICMP\), hardens BT/Audio/Camera/DP-DSC paths \(R08-R16\), and relocates the flight recorder to 0xAF000000 \(DBI\_Dump NoHob, armed on first boot for warm-reboot persistence check in R165\). See records/2026-12-26-r164.md.
- R163 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID 677C55F4-37B0-35B6-AAD6-BE4D1149540C, 3-prop AVB2 VBMeta 2368 B, SHA b340bf6d, UNXNFAT1 margin 395745 B, all 8 host sanitizer gates PASS\): raises adjustable thermal ceiling to 55..120 C \(default 110/115/120 C, max 120/122/124 C &lt; 125 C critical per kaanapali.dtsi\) with updated Hephaestus Thermal.app, defaults independent GPUSS TSENS5 \(hw.baldur\_gpuss\_mode=2, 3-scan qualification, rollback tb-gpu-tsens=0\), adds kern.unixnu\_power\_mode \(0/1/2\) bridge and BALDUR\_ROTATE\_QOS=interactive \(pri=48\), fixes MiWiFi IPv4 ARP expiry blackout + double bpf\_tap\_out + Skywalk en0 Ipkts + Wi-Fi DMA/RX races + idle USB 2.5 s mux storm, and hardens SCMI/Edge/DPU13/Battery/BT/Audio/Camera paths. Awake 120 C 3x sustained CoreMark 8T + Metal Bench passed with 0 resets, new all-time CoreMark 8T record 222779.17 \(+19.4% vs R156; 212553.97 hot at 104.3 C\), GPU steady 1200 MHz on cool GPUSS 80.2-85.7 C \(1699.87-1704.27 FP32 GFLOPS / 62.99 GB/s / 594.45 4K gpu\_fps\), new qos8=initiated highs 5012.5 AC / 5026.7 Battery, 90/90 0.0% loss load-ping soak, and Bilibili HTTP 200 in 0.14-0.17 s. Warm reboot showed ABL zeroes cont\_splash 0xFDEF0000 flight slot \(queued for non-splash storage in R164\). See records/2026-12-26-r163.md.
- R162 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID 19B0FC3E-B5D2-39E2-BE34-27DE95D73BE2, 3-prop AVB2 VBMeta 2368 B, SHA 14a65167, UNXNFAT1 margin 627093 B\): cures R161 invisible mouse cursor + screen flicker by publishing IOMFB CursorPlane=1 via GopDisplayStart.cpp + BaldurOverlay.inc + BaldurDpu13.cpp \(presents=592/latches=592, extra\_only=232/240, l0-partial-rej=0, fault=0, drop=0, ur=0/0, 119.94-120.31 Hz with Battery over16\_7ms=0\), recovers 8-thread initiated scheduling in 0018-baldur-edge.patch \(qos8=initiated AC 5002.0 +5.1% vs R161 / +14.3% vs Legacy, Battery 4906.6 +13.6% vs R161 / +12.1% vs Legacy, interactive/initiated 300/300 Prime\), and verifies physical AC unplug auto-switch ext=1-&gt;0 / pm=1-&gt;2 with zero fake PD cooldown. See records/2026-12-26-r162.md.
- R161 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID 4FA132DD-EE6F-3258-93CC-E917D5E48C5A, 3-prop AVB2 VBMeta 2368 B, SHA f61da6da, UNXNFAT1 margin 620587 B, DEVELOPMENT sched\_edge\_config\_verify\(\) PASS\): adds power-aware dual-profile Edge+DVFS scheduling \(hw.baldur\_sched\_profile=0 auto / 1 AC+bypass / 2 Battery / 3 Legacy, hw.baldur\_batt\_small\_cap\_pct=65, hw.baldur\_sched\_status\), exports lock-free baldur\_power\_source\_state\(\) and baldur\_power\_bypass\_active\(\) \(detected live ext=1 bypass=1 eff=1 edge=1\), extends Prime preference to UI\_APP/GAME\_MODE, and guards P-&gt;E dst\_load==0 fast-escape. Cool steady-state \(&lt;95 C\): AC/bypass keeps interactive/initiated 300/300 on Prime \(725.0/731.6\) with 2+6 aggressive release \(qos8=default 4880.1, bg 1T 602.7 +21.2%\); Battery keeps interactive/initiated 300/300 on Prime \(727.3/731.9\), caps pure-BG small cores strictly at 2362 MHz \(65%\) with Prime idle \(0.1-1.7%\), and auto-unlocks small\_unlock=1 to 3629/4608 MHz under 8T/frame pressure \(qos8=default 4817.6, panel-rate two-moving 120.00 Hz vs AC 119.99 Hz, over16\_7ms=0, zero FPS loss\). See records/2026-12-26-r161.md.
- R160 deployed online via boot\_b double-readback and fully device-verified on TB323FU \(inner UUID 2E91570A-B77E-3090-8000-EC4614727D81, 3-prop AVB2 VBMeta 2368 B, SHA e7dff46b, UNXNFAT1 margin 632186 B, all 8 host sanitizer gates PASS\): achieves first bit-exact SM8850P Iris VPU 4.0 hardware H.264 decode \(READY+DEC\_EXACT cold &amp; warm, exact golden CRCs y=0x164a112f/uv=0xd0fdd23e and SMPTE bars 235/209/144/17, 0 SMMU faults/watchdogs\), verifies DPU 13 live 10-frame 4-layer transparent hardware flip self-test \(VIG0/1 + DMA0/1 + DMA4 + DMA5/INT2, presents=10/latches=10\) while curing R160b cursor flicker/freeze via FullFrameRequired=True \(119.96-120.07 Hz, 200-step cursor sweep 0 stuck\), verifies isolated-rail front camera GC08A8 ID read 6/6 \(0x08a8 at 100/400 kHz\), promotes NativeMetal V2 + adaptive GPU IRQ mode=2 to default desktop \(592.55-599.92 4K compositor fps = 3.25-3.29x vs R154, cold peak 1705.20 FP32 / 1690.83 FP16 GFLOPS / 63.06 GB/s\), enables anti-1-core 8-core full-throttle scheduling \(&lt;95 C, 4492.5-4992.3 Msteps/s\), and verifies audio/BT/Wi-Fi/FairPlay/sleep-wake. See records/2026-12-26-r160.md.
- R159 \(R159a UUID 33ED66D2 / SHA 80558784; R159b UUID 8DAB0A95 / SHA d6d3ef01\) adds 0020-baldur-builtin-boot-args.patch \(PE\_builtin\_boot\_args fallback\), BaldurFairPlayIdentity \(Apple ID login verified live: vmm\_hide\_hits=1459, fairplay\_0x89c\_uses=2, nonce\_0x8a4\_uses=2, aks\_refkey=1\), NativeMetal V2 UBWC 6.0 / direct-IOSurface fast-invalidation patches, DP 1.4a DSC v1.2/FEC parsing + opt-in tb-zc-relbuf-split, hardened BT protocol state machine + check-baldur-bt.py, and Camera/Iris Phase-1 bring-up probes resolved in R160. See records/2026-12-26-r159.md.
- R158 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID F5F75B8B-EDBE-3415-A6FC-D6029C517CCE, 3-prop AVB2 VBMeta 2368 B, SHA 3e4340ad, UNXNFAT1 margin 667580 B\): brings up Qualcomm Iris VPU 4.0 live on SM8850P \(4 ms read-only LUN0 super/vendor\_a vpu40\_2v.mbn load, 128 ms HFI Gen2 READY 14:vfw-4.0:rel0042 PROD on cb=76 coexisting with DPU13 cb=75\), cures external 4K120 zero-copy mode=2 flicker \(user-confirmed completely stable across 1492 flips, copy 76 us, 2-thread dc cvac 290 us, 0 faults/underruns\), fixes asleep warm-reset \(3x asleep bench 0 resets capped 578 MHz/BW3 with live 11/11 TSENS5 GPUSS; awake recovery hits 1290.34 FP32 GFLOPS / 52.01 GB/s / 745.20 4K fps\) and 5/5 display sleep/wake cycles, verifies direct 4K120&lt;-&gt;4K60 switching without rollback, macOS system mirroring, 16B DSC v1.2/FEC capture, WCD9395 mic idle restart, and zero-write Camera Phase-0 census. See records/2026-12-25-r158.md.
- R157 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID 397EB112-4637-3A4B-8AB2-404103804B9C, 3-prop AVB2 VBMeta 2368 B, SHA 428d907e, UNXNFAT1 margin 679664 B\): brings up WCD9395 dual analog microphone capture \(AMIC1+AMIC4 via SoundWire swr2 + LPASS TX Macro + AudioReach TX\_CODEC\_DMA\_TX\_3\) full-duplex alongside AW88461 speakers \(48000.0 Hz, +70.50 dB 1 kHz acoustic FFT jump, +56.50 dB SNR, user-confirmed OK\), serializes ADSP cold-boot ahead of WCN/Wi-Fi \(boot-1 ADSP 896 ms, wq=0, acf=74/74, Wi-Fi/BT ready\), and hardens mode=2 zero-copy with full-page 64-bit hash, shown\_slot rejection, and tbExtHeldZc lifetime guards \(5044 flips, 0 faults/underruns; occasional flash still observed by user so live desktop reverted to flicker-free mode=1 for R158\). Repository renamed to PiPiGaui/UniXNU-baldur with device/baldur default branch and unixnu topic. See records/2026-12-25-r157.md.
- R156 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID E7F167E1-4641-303B-A182-55002CF953C7, 3-prop AVB2 VBMeta 2368 B, SHA 6fc5d14e, UNXNFAT1 margin 684831 B, all 11 kernel.macho segments 16 KiB aligned\): promotes 16 KiB logical pages \(VM16K: ARM\_PGSHIFT=12, PAGE\_SHIFT=14, PAGE\_RATIO=4, hw.pagesize=16384, 13 GiB / 326656 outside pages adopted\) to mainline with zero changes to both GPU drivers, adds AW88461 ACF v0.0.0.1 64-byte DDE parsing \(acf=74/74, user-confirmed volume pumping fixed\), and defers mode=2 zero-copy relbuf until next-frame latch \(latch\_us -75%, 6775 flips, 0 faults/underruns; popup bleed-through cured, residual brief lower-half flash reverted to mode=1 for R157\). Awake &lt;95 C CoreMark hit new records: 1T 31809.15 and 8T 186599.80 \(+11.4%\). Notes transient boot-1 ADSP/WCN race and one asleep warm reset during check151 bench. See records/2026-12-25-r156.md.
- R155 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID 5C77A22E-7057-37A4-9CF3-67371798175E, 3-prop AVB2 VBMeta 2368 B, UNXNFAT1 margin 679894 B, one-boot R150 full150 NativeMetal V2\): adds default-off runtime DPU13 SID 0x0800 SMMU takeover/revert \(hw.baldur\_dpu\_ext\_smmu=0/1/2\) and Phase 2A 4K120 zero-copy scanout, live-verifies CB76&lt;-CB2 + EBUSY interlock + 5160 zero-copy flips \(copyUs \~1204 -&gt; \~260 us, -78.4%, 120.04 Hz, 0 faults/underruns\), hits a new high awake CoreMark 1T 31796.50 \(8T 167480.81\) at &lt;95 C, and root-causes two live findings for R156 \(mode=2 premature relbuf flicker cleared on mode=1; AW88461 acf=0/0 volume pumping from v0.0.0.1 64-byte DDE mismatch\). See records/2026-12-25-r155.md.
- R154 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID 4DF4E5AF-9E8B-37E2-B949-5B9162A42ED2, 3-prop AVB2 VBMeta 2368 B, UNXNFAT1 margin 681216 B, dual native.GPU upgraded to R150 full150 BaldurNativeMetal 43d29f51\): raises GPU SMMU VA to 39-bit \(512 GiB, 8 GiB per app client, 16384 BOs; rollback baldur-gpu-va39=0\), raises default thermal limit to &lt;95 C no throttling \(95/98/101 C + runtime hw.baldur\_thermal\_limit\_c\), adds DPU13 live SMMU census/2 GiB identity/cursor/3-buffer flip protocol, and verifies live compat + one-boot R150 full150 NativeMetal V2 desktop with PG27UCDM 4K120 \(120.00 Hz, 4920+ flips, dp\_under=0\) and Bilibili \(WindowServer 17.3%, WebKit.GPU 2.2%, 0 errors\). See records/2026-12-25-r154.md.
- R153 deployed online via boot\_b double-readback and device-verified on TB323FU \(inner UUID E88F7142-A388-3FD8-9FCC-B8802237E2B9, 3-prop AVB2 VBMeta 2368 B, UNXNFAT1 margin 702010 B\): defaults joint DVFS+BW 7/1/1 \(rollbacks baldur-bw-policy=0, baldur-cpu-joint=0, baldur-gpu-smooth=0\), adds 8192-slot GPU non-contiguous paged BO fallback \(1.7-1.91 GiB live VRAM, 0 mismatches, 0 leaks\), fixes ADSP wifi=3 stagger \(wq=0, vol=86%/att=109\), and cuts DP latch\_us to 4318/4588 us with 99.60/s dual-4K120 panel swaps \(+9.04%, dp\_under=0, dp\_per\_s 81.06 Hz\). See records/2026-12-25-r153.md.
- R152 deployed and device-verified on TB323FU \(inner UUID 920E0406-EAFB-3633-B6BF-BE58B173930E, 3-prop AVB2 VBMeta 2368 B\). Live 8-round dual-4K120 ABBA/BAAB comparing 0/0/0 vs joint 7/1/1 raised panel swaps 91.34 -&gt; 96.30/s \(+5.42%\), app 1% low 63.32 -&gt; 78.71 \(+24.31%\), app p99 13.13 -&gt; 10.72 ms \(-18.32%\), and cut miss\_16.67ms by 86.67% with TSENS5 ch11 DDR at 65.8-67.7 C; external DP latch rate stayed flat \(83.88 vs 83.59 Hz\). See records/2026-12-25-r152.md.
- R151 removes cam=1 from the macOS board profile and boot menu entries and updates 0018-baldur-edge.patch with opt-in baldur-edge-fixpri=1, is\_recommended checks, and deferred IPI safeguards. Deployed and booted on Y700; see records/2026-12-25-r151.md and records/2026-12-25-r152.md.
- With device revision 4d5d1c8 the macOS override resolves 10 components and 186 patches. The iPadOS default resolves 16 components and 111 patches. Each listed patch file was present.
- The macOS profile inserts native\_owner\_macos\_materialize\_library\_apple before patch 0013 adds the board hook. That call is part of the required kern\_exec.c context.
- Patch 0009 touches serial\_console.c on both systems. Check the console\_mirror context separately when changing the shared hunk.
- The macOS board profile requests touch-panel=1, ca-triple-buffer=1 and vsync=165. The last value sets the software scheduling ceiling. The two panel interfaces measured about 120 Hz. The profile sets owned\_memory\_floor to 0x9fe000000 for the 8 GiB bootstrap window and uses patch 0017 to adopt usable runs outside that window.

### Completion criteria {#configuration-completion}

- Both profiles resolve their intended dependencies and apply all patches in order on a clean source tree. The device record covers all selected components and changed paths.

### Current limits {#configuration-limits}

- Configuration resolution does not apply patches. The P0 report records an earlier iPadOS build plan and predates the macOS changes in this fork.

### Next action {#configuration-next_action}

- Replay both patch series against the pinned XNU tree and retain the first failure with its framework and device commits.

### Evidence {#configuration-evidence}

- `host`: [Resolved macOS 26C5035r with the standalone userdata layout and 21 kernel archive entries.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/records/2026-12-23-host.md)
  Command: <code>python -B unixnu status --json --os macos-27.3-26C5035r -D ../UniXNU-baldur</code>. Revision: `4d5d1c84eede23c2b9b778871a1766c41430d6fb`.
- `host`: [Resolved iPadOS 24A446 with the unixnu partition and 13 kernel archive entries.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/records/2026-12-23-host.md)
  Command: <code>python -B unixnu status --json --os ipados-27.0.1-24A446 -D ../UniXNU-baldur</code>. Revision: `4d5d1c84eede23c2b9b778871a1766c41430d6fb`.
- `source`: [Selects profile-specific patch series, archive plans and storage layouts.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/board.toml)
- `source`: [Matches the macOS library materialization call before the board-specific code.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/patches/xnu/core/0013-baldur-source-storage-and-services-hooks.patch)
- `source`: [Upstream P0 and P1 build history, including the earlier iPadOS archive and display fixture changes.](https://github.com/buhuisi/UniXNU-baldur/blob/79c035eeaf789785fc4566c6850cba1ce188f8ed/porting.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Project-Silicium/Mu-Silicium at 08e225dcf92bf954fae48ac6eda3d2d572191d12 with its submodules.
- The TB323FU xbl\_config\_a layout specifies FD\_BASE 0xc6900000, FD\_SIZE 0x300000, UEFI stack 0xC6E0D000 \(0x40000\), framebuffer 0xFC800000 + 0x2B00000 \(1904x3040, stride 7616, a8r8g8b8\), boot\_a limit 100663296 bytes.

### Configuration {#firmware-configuration}

- The board.toml firmware section sets config = "baldur", dsc = "Platforms/Lenovo/baldurPkg/baldur.dsc", fd = "Build/baldurPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd", fd\_base = "0xc6900000", fd\_size = "0x00300000", boot\_partition\_max\_bytes = 100663296, preflight = \["scripts/sync-uefi-baldur.py"\].
- The firmware build selects BALDUR\_PHASE=2 and BUILDID\_STRING=baldur-macos27. The FD occupies 0x300000 bytes at 0xc6900000.

### Procedure {#firmware-procedure}

- Use scripts/sync-uefi-baldur.py to copy the open board overlay into the firmware checkout. The package preflight also runs this step.
- Record the resulting FD size and digest, BootShim output, GOP geometry and DarwinBoot handoff for the selected profile.

### Development findings {#firmware-findings}

- R177n \(records/2026-12-28-r177n.md\) 在本地核对本机原厂 Gen8.2 模块的初始化值、管线、掩码与顺序，未更换固件。临时模块读取接口在实机上不存在。
- R177m \(records/2026-12-28-r177m.md\) 本地核对同机 vendor\_dlkm 中 Gen8.2 模块，54 条保护范围与属性一致。正式镜像未含临时读取接口，实机复查接口不存在。
- R177l \(records/2026-12-28-r177l.md\) 本机 qcom\_q6v5、qnoc-canoe、qnoc-alor 和 icc-bcm-voter 核对 LP0 无 keepalive，零带宽提交 0x40000000。实机命令地址 0x50050。
- R177k \(records/2026-12-28-r177k.md\) 常规三轮 SS3 内核区间 APSS 99.2612%，ADSP、CDSP、SOCCP 各 100%，DRV2 t3 至 t6 未使能。
- R177j \(records/2026-12-28-r177j.md\) 常规三轮 SS3 的 APSS、ADSP、CDSP、SOCCP 驻留为 99.2599%、99.9602%、100%、99.6677%。DRV2 t3 至 t6 无使能。
- R177i \(records/2026-12-28-r177i.md\) AOP freqsync 读取 DDR 频率行。四轮休眠的 16 组 SMEM 驻留记录有效。DRV2 休眠与唤醒槽仍无命令。
- R177h2 \(records/2026-12-28-r177h2.md\) 核对原厂 adsp\_sleepmon 和 qcom\_stats 统计方法，按需发送 AOP freqsync，读取 19 行 DDR 状态和频率记录。
- R177g \(records/2026-12-28-r177g.md\) LPASS 采用原厂 SMP2P 第 12 位和 IPCC 3/2，出站项 429，入站 443。未分配可选全局项 512。
- R177f \(records/2026-12-28-r177f.md\) GEN8.2.0 硬件调度路径顺序，IFPC 0x1680 后发 MINBW 0x11e00。两条命令各 4 字，回执与消费一致。
- R177e \(records/2026-12-28-r177e.md\) 原厂 APPS RSC 的活动组为 0 至 2，休眠组 3、4，唤醒组 5、6。未配置 CONTROL\_TCS，不写唤醒时间和共享资源。
- R177d \(records/2026-12-28-r177d.md\) Iris 解码器在 CAPTURE 启流、输入提交完成后才开始等待。保留无进展 2 秒的完成超时。
- R177b \(records/2026-12-28-r177b.md\) 六次 AOP 启动查询分别围绕 ADSP、CDSP 的代理请求与交接，时间段不重叠。
- R177a \(records/2026-12-28-r177a.md\) 按原厂 qcom\_stats 协议读取 SMEM 全局及私有记录，AOP DDR 与 CX 应答共用 0x1f0 位置，79 次查询均成功。
- R177 \(records/2026-12-28-r177.md\) CPUCP 协议 0x80 GET 0x11 返回 62 项遥测表，校验 SS3 名称。读取 RPMh v4 的 aosd、cxsd 和 ddr 记录。
- R176z \(records/2026-12-28-r176z.md\) Gen8 GENERAL\_11、DTCM+4 及共享页第 18 项一致，HFI 两表确认与 TCS1 档位均匹配。
- R176y \(records/2026-12-28-r176y.md\) 重发已接受的 level=1 和 bw=0，核对应答原头。两档混合负载各 55 次取样，TCS1 与请求一致。
- R176x \(records/2026-12-28-r176x.md\) 核对原厂 canoep 设备树和 gpucc-canoe、debugcc-canoe、clk-qcom 时钟路径。原厂最低 GMU 档使用 PLL0 even 与 0x201，HUB 150 MHz。
- R176w1 \(records/2026-12-28-r176w1.md\) 按原厂 Gunyah 返回的资源索引与绝对中断号分配独占 SPI。已处理状态 8 的 x4 截止时间，实机主要出现状态 1，未见状态 8。
- R176v2 \(records/2026-12-28-r176v2.md\) 对照原厂 camcc-canoe 与 pinctrl-canoe 模块，核对 CCI0、CSIPHY3 时钟及 GPIO109/110 复用。325 项后摄初始化表与同机 Linux 驱动逐项相符，未修改固件。
- R176u1 \(records/2026-12-28-r176u1.md\) 本机 GMU 0x50030021 的 0x16bd4 路径提取三组六位依赖，0x14f68 路径设置 TCS 槽。未改固件。
- R176t \(records/2026-12-27-r176t.md\) 原厂 Gunyah RM 给出两个不同的代理 vCPU 句柄，按标签 0/1 匹配。Linux 6.12.41 两核均为 EL1。未接入 Apple Hypervisor.framework。
- R176r \(records/2026-12-27-r176r.md\) AV1 仅在 CAPTURE 启动后请求 STOP。原机完成请求 293 次，排空尝试 0 次，空闲关闭前续帧 117 次。
- R176q1 \(records/2026-12-27-r176q1.md\) 原厂 RM 实机支持四包请求，796 B 载荷，单一共享句柄。各次 x0=80100000，PSCI 关机退出类型 1。
- R176p1 \(records/2026-12-27-r176p1.md\) 原厂 Gunyah RM 在首版 VM\_START 返回 3。修订版采用 FDT 头部保留表、分段 SHARE，实机原始 x0=80100000，PSCI 1.1，GICv3。
- R176o \(records/2026-12-27-r176o.md\) 按原厂 Canoe 顺序请求六处 GPUCC bit 0。93a4 和 90cc 的使能在写入前已置位。
- R176n \(records/2026-12-27-r176n.md\) 原机两份 vendor\_boot 中 gpucc-canoe.ko 完全相同。反汇编确认 PLL 配置后六处 bit 0 请求，其中三处在本轮执行。
- R176i \(records/2026-12-27-r176i.md\) 在释放 CM3 前按 Gen8 顺序初始化 RPMh 状态和 GBIF，固件启动后只读观测 TCS、RSCC 和上电状态。固件未改动。
- R176g \(records/2026-12-27-r176g.md\) 使用原厂 Gunyah RM，未变更固件。物理 EL2 仍由 Gunyah 持有。
- R158 adds vpu40\_2v.mbn as optional 7th firmware slot in scripts/inject-baldur-firmware.py and BaldurAddonFw.cpp while loading stock vendor\_a:/firmware/vpu40\_2v.mbn read-only from LUN 0 super at runtime. See records/2026-12-25-r158.md.
- The platform package preserves the existing panel scanout. Stock Qualcomm DXE binaries can disable the clocks that sustain it.
- The phase-2 BaldurPayloadDxe library list binds ExtractGuidedSectionLib to the MdePkg DXE implementation alongside LzmaCustomDecompressLib. The package still uses the existing 3 MiB FD region.
- The local macOS 27.3 \(26C5035r\) image b1051d1ff14ed438 reached a visible desktop. Image identifiers in this record are boot image SHA-256 prefixes.

### Completion criteria {#firmware-completion}

- Firmware image builds from a clean format-2 checkout, enters UniXNU through BootShim/DarwinBoot, publishes the framebuffer and preserves the documented memory reservations inside the 3 MiB FD window.

### Current limits {#firmware-limits}

- A matching clean source revision and full firmware handoff log are missing for the local images. The gen80200 digests in proprietary-files.txt refer to the upstream 2.0.12.088 extraction. The 2.0.12.043 files require independent verification.

### Next action {#firmware-next_action}

- Build the FD from pinned checkouts and save its hash with the exact boot image, profile and menu parameters.

### Evidence {#firmware-evidence}

- `source`: [Defines the board-specific UEFI modules.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/firmware/Platforms/Lenovo/baldurPkg/baldur.dsc)
- `source`: [Stages the overlay in the Mu-Silicium checkout.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/sync-uefi-baldur.py)
- `source`: [Names the additional local touchscreen and audio firmware inputs.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/inject-baldur-firmware.py)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- The eight Oryon cores use cluster 0 MPIDRs 0x0, 0x100, 0x200, 0x300, 0x400, 0x500 \(6 cores\) and cluster 1 MPIDR 0x10000, 0x10100 \(2 cores, Aff2 = 1\).
- PSCI method smc, GICv3 distributor 0x17000000 \(0x10000\), redistributors 0x17080000 \(0x200000, stride 0x40000\), arch timer 19.2 MHz \(scaled macOS timebase 24 MHz\), IPI SGI 1.

### Configuration {#cpu-configuration}

- soc/sm8850/configs/sm8850.config enables ARM\_DT\_PLATFORM, ARMCPU, NATIVE\_ARCH\_TIMER and NATIVE\_PAN. sm8850.dtsi defines the 19.2 MHz timer and GIC.
- The default iPadOS series uses the SoC virtual timer and power-context patches. The macOS series supplies its own board patches and uses timebase-hz=24000000.

### Procedure {#cpu-procedure}

- Compile the board DTS and check each affinity against the MPIDR map. Record per-core scheduler, timer and IPI events during boot.
- Build the flat and cached FreeRTOS examples per package/BaldurArmCpu/README.md. Check guest SCTLR, compare counter ticks against accepted timer interrupts, verify output and confirm VMID and memory reclamation.

### Development findings {#cpu-findings}

- R177p \(records/2026-12-28-r177p.md\) 八核在线。Linux 混合负载 16 次、睡后命令 14 次、FreeRTOS 20 次与 EL0 任务 7 次通过。
- R177o1 \(records/2026-12-28-r177o1.md\) 八核在线。Gunyah 混合负载 Linux 16 次、唤醒后命令 14 次、FreeRTOS 20 次和 EL0 任务 7 次通过。
- R177n \(records/2026-12-28-r177n.md\) 八核在线。Gunyah 混合负载 Linux 16 次、唤醒后命令 14 次、FreeRTOS 20 次和 EL0 任务 7 次通过。
- R177m \(records/2026-12-28-r177m.md\) 八核在线。Gunyah 混合负载 Linux 16 次、唤醒后命令 14 次、FreeRTOS 20 次和 EL0 任务 7 次通过。
- R177l \(records/2026-12-28-r177l.md\) 七轮恢复八核，PSCI 返回 150 次，错误和短返回均为 0。满电 36 秒 SS3 内核窗口 APSS 99.0155%。Gunyah Linux 16 加 14 次、FreeRTOS 20 次、EL0 七次。
- R177k \(records/2026-12-28-r177k.md\) 常规四轮恢复八核。Gunyah Linux 并发 16 次、另 14 次，FreeRTOS 20 次、EL0 7 次。
- R177j \(records/2026-12-28-r177j.md\) 八次休眠均恢复八核。Gunyah Linux 并发 16 次、另 14 次，FreeRTOS 20 次、EL0 7 次。
- R177i \(records/2026-12-28-r177i.md\) 四轮睡后八核在线。Gunyah Linux 并发 16 次、另 14 次，FreeRTOS 20 次、EL0 7 次。
- R177h2 \(records/2026-12-28-r177h2.md\) 息屏视频初始化按引用计数短时提高 OPP 下限，遵守电池和温控限制。四次恢复八核，Linux 62 次、FreeRTOS 20 次、EL0 7 次。
- R177g \(records/2026-12-28-r177g.md\) 四次定时唤醒均恢复八核。Gunyah Linux 30、FreeRTOS 20、EL0 7 次验证。
- R177f \(records/2026-12-28-r177f.md\) 四轮唤醒恢复八核。Gunyah Linux 30、FreeRTOS 20、EL0 7 次验证。
- R177e \(records/2026-12-28-r177e.md\) 四轮唤醒恢复八核，SS3 的 CPUCP 与 APSS 次数对齐。
- R177d \(records/2026-12-28-r177d.md\) 接电三轮 8 核恢复，PSCI、CPUCP 和 APSS 次数一致。Linux 30 次、FreeRTOS 20 次和 EL0 7 次通过。
- R177b \(records/2026-12-28-r177b.md\) PSCI、CPUCP 和 APSS 三路次数一致，七轮均恢复 8 核。Linux 30 次、FreeRTOS 20 次和 EL0 7 次通过。
- R177a \(records/2026-12-28-r177a.md\) APSS 全局 631 记录增加 456366084 ticks。每轮恢复 8 核。Linux 30、FreeRTOS 20、EL0 7 次均回收。
- R177 \(records/2026-12-28-r177.md\) v6 计数器 60/61 为 ss3ent\_0 与 ss3tnr\_0。五轮均恢复 8 核。Linux 30 次、FreeRTOS 20 次与 EL0 7 次全部回收。
- R176z \(records/2026-12-28-r176z.md\) Linux 46 次全部回收，单核 16 次、双核 30 次。FreeRTOS 20 次和 EL0 任务 7 次均通过。
- R176y \(records/2026-12-28-r176y.md\) Linux 单核 16 次、双核 30 次。SS3 后双核 14 例。FreeRTOS 20 次和 EL0 任务 7 次均通过。
- R176x \(records/2026-12-28-r176x.md\) Linux 单核 8 次、双核 22 次，FreeRTOS 20 次和 EL0 任务 7 次。唤醒后双核 14 例正常退出。
- R176w1 \(records/2026-12-28-r176w1.md\) 从 RM 获取主次核代理中断 995 和 996。高精度内核下 63/64 对中断快于轮询。双核 24 次 125 微秒等待的完整请求中位数从 92323.5 降至 32763.5 微秒。物理 EL2 仍由 Gunyah 管理。
- R176v2 \(records/2026-12-28-r176v2.md\) Linux 单核 8 次、双核 22 次，FreeRTOS 20 次，EL0 任务 7 次均退出并回收。SS3 后双核命令 14 例通过。
- R176u1 \(records/2026-12-28-r176u1.md\) 原厂 Gunyah 单核 Linux 8 次、双核 22 次，FreeRTOS 20 次、EL0 7 次全部退出并回收。
- R176t \(records/2026-12-27-r176t.md\) Linux 双核 101 次、单核 57 次全部关机并释放。PSCI 启动次核，taskset 实测两核分别执行。双进程计算 42 组中双核更快 41 组。
- R176r \(records/2026-12-27-r176r.md\) 14 次 BusyBox、20 次 FreeRTOS、7 次分页 EL0 通过。物理 EL2 由原厂 Gunyah 管理。
- R176q1 \(records/2026-12-27-r176q1.md\) 原厂 Gunyah EL1 运行 112 次 Linux 命令与 22 次原 CRC 任务，系统休眠前后正常。另有 20 FreeRTOS 和 7 EL0 任务通过。
- R176p1 \(records/2026-12-27-r176p1.md\) Linux 6.12.41 在 EL1 实跑 100 次，PID 1 创建子进程并验证输入，往返中位数 34828.5 µs。FreeRTOS 20 次及分页 EL0 7 次回归通过。
- R176o \(records/2026-12-27-r176o.md\) 20 次 FreeRTOS 和 7 次分页 EL0 任务全部通过，160 次有效节拍和 160 次唤醒。
- R176n \(records/2026-12-27-r176n.md\) 20 次 FreeRTOS 共 160 个有效节拍、160 次唤醒，均满足时间下限。7 次 EL0 来宾回归通过。
- R176m \(records/2026-12-27-r176m.md\) 实测 PPI 27 到达时距到期还差 18866 个计数，改用状态和截止时刻共同判断。880 次验收中 9848 个有效节拍均满足总时长下限。息屏主机往返中位 21894 降至 13018 µs。
- R176k1 \(records/2026-12-27-r176k1.md\) 20 次 FreeRTOS 与 7 次普通来宾输出一致并退出。亮屏空输入一轮在 8.504 ms 内收到 9 次 PPI 27，计时不符合预期，需核对到期状态。
- R176j \(records/2026-12-27-r176j.md\) FreeRTOS V11.2.0 在原厂 Gunyah 单 vCPU 来宾内独立调度。100/100 次共 934 次 PPI 27 中断与 934 次抢占唤醒，主机往返中位 11603 µs。物理 EL2 由 Gunyah 管理。
- R176i \(records/2026-12-27-r176i.md\) Gunyah 分页 ELF 运行 10 次，主机往返中位 2792 µs，另做回传和滤波各 1 次，12 次均正常退出。
- R176h \(records/2026-12-27-r176h.md\) 息屏 50 对灰度任务主机往返中位数 17748.5→7064.5 µs，45 对更快。1 秒间隔的 25 对为 17123→6313 µs。亮屏不请求下限。
- R176g \(records/2026-12-27-r176g.md\) 运行 50 次带可写数据的 AArch64 ELF，每次重新初始化。灰度均衡结果合计 409770 B 逐字节相符。
- R176f \(records/2026-12-27-r176f.md\) IRQ 993 上升沿路由 a007。相同分页图像任务在 SS3 前后 50 对测试的主机往返中位数由 13011.5 µs 降至 2371.5 µs，49 对更快。
- R176e \(records/2026-12-27-r176e.md\) 来宾 EL1 监控程序启用分页及指令与数据缓存。50 对相同图像测试中，EL0 程序输出全部与参考值相符，主机往返中位耗时从 22.587 ms 降到 13.257 ms。
- R176d \(records/2026-12-27-r176d.md\) Y700 已能从命令行提交独立 AArch64 来宾程序。原厂 Gunyah 虚拟机内完成中文回传和 128×128 灰度图处理各 50 次，结果逐字节相符。XNU 仍在 EL1，未接通苹果 Hypervisor.framework。
- R176c1 \(records/2026-12-27-r176c1.md\) CPU 自动调频阶段仅在连续相机转换时设置各簇最高 OPP 索引的三分之一向上取整作为下限。保留电池和热限频，结束立即撤销。熄屏回读 1440/1978 MHz，结束 384/768 MHz。
- R176b \(records/2026-12-27-r176b.md\) 通过原厂 Gunyah 运行 EL1 来宾，使用虚拟 GICv3 的 PPI 27。跨 SS3 100 次均正确执行 EOI 与 ERET，输出为输入加 27。XNU 仍在 EL1。
- R176 \(records/2026-12-27-r176.md\) 单 vCPU 实机 100 轮，EL0 两次 SVC、EL1 异常返回、19.2 MHz 虚拟定时器到期状态和输出全部核对。未测试虚拟定时器中断递送或 Apple 系统框架。
- R175z1 \(records/2026-12-27-r175z1.md\) XNU 在 EL1 使用 Gunyah 创建普通来宾。单 vCPU 读取 CurrentEL=4 并按本轮输入运算，主机独立核对 14/14，含 SS3 后 3 次。未验证嵌套 EL2 或通用来宾系统。
- R175x \(records/2026-12-27-r175x.md\) An EL1 client can use the local Gunyah RM queues. Current VMID is 3, and the 14 dynamic allocations returned 128. No guest instructions or Hypervisor.framework operations were executed by this probe.
- R175w \(records/2026-12-27-r175w.md\) CurrentEL reads EL1 with PFR\_EL2=1. SMCCC vendor ID via SMC matches Gunyah. HVC IDENTIFY reports v1, variant 0x51, API info 0x5100000000008001. No claim of EL2 ownership or host VM support.
- R175s \(records/2026-12-27-r175s.md\) SS3 0x0200c354 retains context with a 500 ms wake poll and a finite deadline. On the final kernel 56/56 calls returned inline without errors or short returns. All eight cores resumed on each of four timed wakes.
- R173 extends ArmCpu.cpp with PSCI 1.0 OSI mode setup \(PSCI\_SET\_SUSPEND\_MODE 0x8400000F on CPU0 before secondary bring-up, opt-in platform-sleep-osi\) and GICD register save/restore context for upcoming SM8850P SS3 \(0x0200C354\) deep sleep, keeping platform-sleep=0 boot default while deployed live on TB323FU R173k. See records/2026-12-27-r173.md.
- R172c fixes boot-time 7-core PSCI C4 mask 0xFE in ArmCpu.cpp \(live-verified 324,047/324,047 zero-error C4 cycles across CPU 1..7 right from boot: c1=62061, c2=46641, c3=35509, c4=27447, c5=22301, c6=72251, c7=57837, errors=0\) and adds ArmCpuSleep.h secondary PSCI\_CPU\_OFF/wake orchestration hooks for native platform sleep Phase 1 \(platform-sleep=0 default, tested via ASan/UBSan Test \#10\). See records/2026-12-27-r172.md.
- R167 adds 0021-baldur-c4.patch \(opt-in per-core PSCI C4 retention 0x00000004 in \_cpu\_idle with matching \#0xba5 PAC signing in ArmCpu.cpp, default c4=0, mask=0x80, strictly no CL5/SS3\) and hw.baldur\_cpufreq\_diag \(PDP before/set/after limits + opp26..28 telemetry\) alongside hw.baldur\_psci\_c4 / hw.baldur\_psci\_c4\_mask. Live TB323FU verified c4\_ready=1 feat=3, d0 sustained=3628800 \(28 opps\) / d1 sustained=4396800 \(29 opps, max=4608\), and zero-error C4 round-trips on Prime cores \(c6=1393/1392, c7=2733/2732, errors=0, last=0\) before restoring default c4=0. See records/2026-12-26-r167.md.
- R165 decouples 20 ms coalesced GPU interactive preboost in BaldurScmiCpufreq.cpp \(baldur\_a840\_kick\_display\(\) on touch/UI input\) so UI interaction wakes GPU clocks cleanly alongside CPU scheduling without waiting for the next 9 ms DCVS window. See records/2026-12-26-r165.md.
- R163 raises adjustable CPU thermal wall to 55..120 C \(default 110/115/120 C, max 120/122/124 C &lt; 125 C critical per kaanapali.dtsi\), adds Battery T3 OPP0 guard + display-active video-decode small-core unlock \(850/550 permille\), bridges kern.unixnu\_power\_mode \(0/1/2\) to BaldurScmiCpufreq + 0018-baldur-edge.patch, and fixes SCMI db\_width plus Edge init/mode synchronization. Live TB323FU verified 110/120 C switching \(121/54 EINVAL\), kern.unixnu\_power\_mode 0-&gt;1-&gt;2-&gt;0 switching, new CoreMark 8T record 222779.17 \(+19.4% vs R156; 212553.97 hot at 104.3 C with 0 resets across 3x sustained CPU+GPU rounds\), and new qos8=initiated highs 5012.5 AC / 5026.7 Battery \(interactive/initiated 300/300 Prime\). See records/2026-12-26-r163.md.
- R162 refines 0018-baldur-edge.patch to allow overloaded Prime-preferring initiated threads to spill onto idle E-cores \(removing the R161 8T contention bottleneck while keeping interactive/initiated 300/300 on Prime when uncontended\): live TB323FU qos8=initiated jumped to 5002.0 Msteps/s on AC \(+5.1% vs R161 4758.9, +14.3% vs Legacy 4377.7\) and 4906.6 Msteps/s on Battery \(+13.6% vs R161 4320.3, +12.1% vs Legacy\), qos8=default held 4879.0 AC / 4829.0 Battery \(changes=196/158 vs Legacy 501\), pure-BG taskpolicy -b stayed capped at 2362 MHz on Battery \(Prime 0.2%\), and physical unplug cleanly switched pm=1-&gt;2 with zero FPS loss \(Battery 119.94-120.31 Hz, over16\_7ms=0\). See records/2026-12-26-r162.md.
- R161 implements power-aware dual-profile Edge+DVFS scheduling for the 6+2 Oryon layout \(hw.baldur\_sched\_profile=0 auto / 1 AC+bypass / 2 Battery / 3 Legacy, hw.baldur\_batt\_small\_cap\_pct=65, hw.baldur\_sched\_status\): updates 0018-baldur-edge.patch \(zero-fuzz\) with baldur\_edge\_want\_prime\(\) incl. UI\_APP/GAME\_MODE, dynamic baldur\_edge\_apply\_mode\(1\|2\|3\), and P-&gt;E dst\_load==0 protection in sched\_edge\_migration\_check\(\) and sched\_edge\_pset\_steal\_thread\(\). Verified live on TB323FU \(UUID 4FA132DD, sched\_edge\_config\_verify\(\) PASS\): AC/bypass keeps interactive/initiated 300/300 on Prime and boosts bg 1T +21.2% / qos8=default 4880.1; Battery keeps interactive/initiated 300/300 on Prime, caps pure-BG small cluster at 2362 MHz \(65%\), and auto-unlocks small\_unlock=1 to 3629/4608 MHz under frame/Prime pressure \(120.00 Hz two-moving, over16\_7ms=0\). Note qos8=initiated 8T contention traded 4758.9/4320.3 vs legacy 4987.6 to keep interactive threads anchored on Prime. See records/2026-12-26-r161.md.
- R160 enables aggressive anti-1-core 8-core scheduling by default \(hw.baldur\_cpufreq\_mode=3, hw.baldur\_cpu\_joint\_policy=3, hw.baldur\_edge\_fixpri=1, hw.baldur\_bw\_policy=7, hw.baldur\_thermal\_limit\_c=95\) with updated 0018-baldur-edge.patch and BaldurScmiCpufreqProto.c. Live TB323FU baldur-metal-check cpu-qos8 verified balanced 8-core execution \(verified=8, missed=0\): 4492.5 Msteps/s default / 4361.4 Msteps/s initiated under post-load R160g and 4772.4 / 4992.3 Msteps/s cold peak on R160c \(+42.0% / +38.2% vs baseline\). See records/2026-12-26-r160.md.
- R156 awake &lt;95 C CoreMark under VM16K \(16 KiB logical pages\) set new all-time project highs: 1T 31809.15 iter/s \(31766.20 with PG27UCDM 4K120 online\) and 8T 186599.80 iter/s \(17.149 s, +11.4% over R155 167480.81\). See records/2026-12-25-r156.md.
- R155 awake &lt;95 C CoreMark regression \(600k iter, CB76 mode=1 active throughout\) reached a new project-high CoreMark 1T 31796.50 iter/s \(18.870 s, Validated, beating R64 Clutch 31788.08 and R66b Edge 31448\) and CoreMark 8T 167480.81 iter/s \(28.660 s, Validated, cpu\_tier engaged at &gt;=95 C\). See records/2026-12-25-r155.md.
- R154 raises default CPU thermal tiers to 95/98/101 C \(clear 92/95/98 C, preserving emergency hard wall\) and adds baldur-therm-c=&lt;55..95&gt; boot-arg plus runtime RW sysctl hw.baldur\_thermal\_limit\_c. Device-verified on Y700: runtime 95 -&gt; 70 -&gt; 95 switching took immediate effect, and 75-92 C load stayed at cpu\_tier=0 \(up to 3629/4608 MHz\). See records/2026-12-25-r154.md.
- R153 enables hw.baldur\_cpu\_joint\_policy=1 \(WUJI\_CPU\_JOINT\_PER\_CLUSTER\_T1\) by default via baldur\_cpu\_joint\_policy\_set\(\) \(rollback baldur-cpu-joint=0\), verified live on Y700 alongside joint BW/GPU policy 7/1/1. See records/2026-12-25-r153.md.
- R151 adds default-off hw.baldur\_cpu\_joint\_policy \(per-cluster Tier 1 with -6 C sibling coupling, global T2/T3 wall, and display boost\) and XNU Edge deferred-IPI/fixpri guards. Verified on host with ASan/UBSan in scripts/check-baldur-r151.py and full kernel link; not yet deployed or device-verified. See records/2026-12-25-r151.md.
- R68b verifies automatic low battery current on stock PPS, restore on detach and re-entry on reconnect. No physical isolation claim. System Settings visibility correlates with slower window moves. See records/2026-12-24-r68.md.
- R67 verifies 11 GPUSS channels. A CPU proxy missed 82.2 C in a compute workload. Independent control is experimental with a measured FP16 regression. See records/2026-12-24-r67.md.
- R66b adds per-cluster TSENS sample metadata and permits default QoS spill to Prime. CoreMark 8T median 179930, still 2.79% below R64. See records/2026-12-24-r66.md for thermal and display measurements.
- R65b runs XNU Edge with 6 + 2 active CPUs. Foreground and initiated pthread samples moved to Prime. Eight-thread CoreMark regressed 6.22% versus R64. Restored 13941866496 bytes with window-auto=0. See records/2026-12-24-r65.md.
- R46 adaptive CPU, five fixed-work samples per case. Median single-thread 600.6 Msteps/s and eight-thread 4738.0 Msteps/s with consistent checksums. This short test does not establish sustained clocks.
- R46 counts a cold rendering burst after four submissions within 40 ms in adaptive mode. Test touch-to-vote latency and sustained frequency per cluster under the existing thermal limits.
- The architecture series already includes the AFF2 mask change. Reapplying the original SoC patch caused a context conflict in machine\_routines.c. The two remaining SoC patches are specific to the iPadOS build plan.
- Both board profiles select the local ArmCpu archive. A desktop image alone cannot confirm that every core reached the scheduler.

### Completion criteria {#cpu-completion}

- All 8 CPUs reach the scheduler checkpoint and timer/IPI handling works on every enabled core. All patches apply in order without conflicts.

### Current limits {#cpu-limits}

- No complete per-core interrupt and timer log is available for either profile.
- Stock Gunyah owns physical EL2. Trusted Linux guests run with one or two proxy vCPUs. FreeRTOS is single-core. No nested EL2 or Apple Hypervisor.framework support. A single guest run call has no independent preemption.

### Next action {#cpu-next_action}

- Measure scheduling overhead and wake latency for a sleeping vCPU under contention.
- Compare the observed affinity and timer rate for CPUs 6 and 7 with the low cluster, then check IPI delivery on all cores.

### Evidence {#cpu-evidence}

- `source`: [Provides the board CPU implementation.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurArmCpu/ArmCpu.cpp)
- `source`: [Lists the two SoC patches in the iPadOS chain.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/soc/sm8850/patches/xnu-12377/series)

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- The 16 GiB model has a contiguous 13 GiB high bank at 0x8c0000000..0xc0000000. The lower banks contain firmware reservations listed in device/memory-map-baseline.txt.
- splash\_region 0xfc800000..0xff300000 \(0x2b00000\), APPS SMMU 0x15000000 \(0x200000\), UFS SID 0x60, USB SID 0x40, GMU SID 0x5.

### Configuration {#memory-configuration}

- The board.hardware table sets dram\_base = "0x8c0000000", apps\_smmu = "0x15000000", apps\_smmu\_size = "0x200000", framebuffer\_base = "0xfc800000", framebuffer\_aperture = "0x2b00000".
- The payload.adt table sets owned\_memory\_size = "0x200000000" \(8 GiB inside the 13 GiB high bank\), owned\_memory\_excluded\_ranges = 64, owned\_memory\_outside\_ranges = 64.
- Component ArmSmmu4K provides 4 KiB GPU/IOMMU page tables beside the 4 KiB CPU pages. The memory section of hardware.toml describes the high DDR bank.

### Procedure {#memory-procedure}

- Cross-check dts/baldur.dts memory and reserved-memory nodes against device/memory-map-baseline.txt and hardware.toml.
- On device, dump the UEFI memory map to confirm the owned-memory window stays inside 0x8c0000000..0xc0000000 and avoids lcp\_dare.

### Development findings {#memory-findings}

- R177p \(records/2026-12-28-r177p.md\) 三轮 SS3 的准备、休眠与恢复窗口中 DDR 547 MHz 档合计 56.312720/59.493307 秒，约 94.6539%。
- R177o1 \(records/2026-12-28-r177o1.md\) 三轮 SS3 含准备和恢复时，DDR 在 547 MHz 驻留 46.815280/58.134400 秒，约 80.5294%。
- R177n \(records/2026-12-28-r177n.md\) 三轮 SS3 含准备和恢复时，DDR 在 547 MHz 驻留 52.408320/61.358613 秒，约 85.4131%。
- R177m \(records/2026-12-28-r177m.md\) 三轮 SS3 含准备和恢复期间，DDR 在 547 MHz 驻留 53.061307/58.039147 秒，91.4233%。
- R177l \(records/2026-12-28-r177l.md\) DDR 第 2 项交接后仍为 0x21000400。三轮常规 SS3 中 547 MHz 占 71.8609%，满电复测两轮 89.6471%，包含准备与恢复，条件不同。
- R177k \(records/2026-12-28-r177k.md\) 三轮 SS3 包含准备和恢复的 DDR 547 MHz 驻留 61.359493/69.312827 秒，占 88.5255%。整机离电功耗未测。
- R177j \(records/2026-12-28-r177j.md\) 三轮 SS3 包含准备和恢复的 DDR 547 MHz 驻留 56.073920/59.017813 秒。接电，未测离电功耗。
- R177i \(records/2026-12-28-r177i.md\) 解锁且无提交与交换的独立四段复测，DDR 加权频率从 5299.65 降至 1620.98 MHz，最高频驻留从 99.1172% 降至 0.1992%。接电测试。
- R177h2 \(records/2026-12-28-r177h2.md\) Iris 从 1 MiB 起用 IOKit 可分页映射，prepare 锁页后检查 40 位物理段并建立 SMMU 映射。三轮并发未复现分配失败。
- R177g \(records/2026-12-28-r177g.md\) 新建出站表时核对大小，已启动对端只复用有效项。同字其他位及 master-kernel 内容保留。
- R177f \(records/2026-12-28-r177f.md\) 在既有 GMU 映射和固件版本检查内读取功能字和计时关联字。保留原性能、带宽表和活动投票。
- R177e \(records/2026-12-28-r177e.md\) DRV2 只读观察复用 16 KiB 映射范围。两类 DSP 的共享资源请求未修改。
- R177d \(records/2026-12-28-r177d.md\) AV1 冷启动组驱动输入与输出各 6394 帧，全部会话释放。原文件哈希不变。
- R177c \(records/2026-12-28-r177c.md\) 私有文件映射修正两条原片的各 90 个依赖字节，按区间最多 512 KiB 分次应答。原片哈希未变。
- R177b \(records/2026-12-28-r177b.md\) 87 次运行期采样 DDR\[2\] 均为 0x21000400。48 次 GPU 与 MEMLAT 交叉试验通过。
- R177a \(records/2026-12-28-r177a.md\) 48 次交叉试验中高下限对应 DDR\[1\]=0x20003ee3 共 24 次。DDR\[2\] 在 79 次采样中均为 0x21000400，来源待核对。
- R177 \(records/2026-12-28-r177.md\) MEMLAT 与遥测复用通道锁和序号，五轮 11 个监控器均有效。Linux 内存池复用 29 次。
- R176z \(records/2026-12-28-r176z.md\) 在 GMU 的 0x6000c000 映射独立 4 KiB 页，长度 1024 个字。Linux 内存池复用 45 次。
- R176y \(records/2026-12-28-r176y.md\) Linux 46 次退出回收，内存池复用 45 次。Metal 每轮比较 2064384 个字和 20611584 个像素。
- R176x \(records/2026-12-28-r176x.md\) 30 次 Linux 来宾均完成内存回收，Metal 每轮比较 2064384 个字和 20611584 个像素。
- R176w1 \(records/2026-12-28-r176w1.md\) 等待事件使用静态序列，次核退出后屏蔽中断再回收。86 次 Linux 回归复用 24 MiB 池，另有 20 次 FreeRTOS 和 7 次 EL0 任务，均无残留。
- R176v2 \(records/2026-12-28-r176v2.md\) 后摄每行 5100 字节按 16 字节对齐为 5104。两槽各留 16 KiB 检查尾部，SMMU bank 73、slot 113，末尾无改写，退出未持有映射。
- R176t \(records/2026-12-27-r176t.md\) 两核共享 24 MiB 来宾 RAM，48 段各 512 KiB，主线程确认次线程退出才回收。158 次中复用 142 次，未遗留固定页。
- R176r \(records/2026-12-27-r176r.md\) Linux 用例复用 24 MiB 来宾内存 13 次，全数回收。FreeRTOS 比对 156222 字节。
- R176q1 \(records/2026-12-27-r176q1.md\) 首版 2 MiB 连续分配再次 ENOMEM。改为 48 段各 512 KiB，四包一次 SHARE。134 次全部回收，104 次复用，准备时间中位数 7589.5 降至 619 µs。
- R176p1 \(records/2026-12-27-r176p1.md\) 首次 32 MiB 连续分配重试失败。改为 12 段各 2 MiB 一次 SHARE，实机 100 次全部回收。单次内存准备最长 49921 µs。
- R176o \(records/2026-12-27-r176o.md\) 27 次虚拟机运行均释放 VMID 并回收共享区，FreeRTOS 输出 156222 字节一致。
- R176n \(records/2026-12-27-r176n.md\) 27 个 2 MiB 来宾内存区全部回收，未增加心跳预留空间。
- R176m \(records/2026-12-27-r176m.md\) 来宾 EL1 自建 4 张 4 KiB 页表，指令和数据缓存启用，退出清理输出与邮箱。3589244 字节一致，880 次回收通过。
- R176k1 \(records/2026-12-27-r176k1.md\) 在三个原有记录槽中错位保存共 27 份阶段数据，未扩大预留内存。27 次虚拟机内存全部回收。
- R176j \(records/2026-12-27-r176j.md\) 每次独立申请 2 MiB，明确回收后读取结果。100 次来宾 OS 与 12 次普通任务全部退出、重置、释放 VMID，无待回收内存。
- R176i \(records/2026-12-27-r176i.md\) 12 次来宾均收回 2 MiB 共享区和 VMID。相机四槽队列满时先停流再解除 DMA 映射，阻塞和正常会话均无留存。
- R176h \(records/2026-12-27-r176h.md\) 112 次虚机运行后全部收回内存和 VMID。前摄四槽队列拷贝转换结果，消费者不持有 DMA 页面。
- R176g \(records/2026-12-27-r176g.md\) 来宾 24 KiB RX 与 40 KiB 可写非执行段分开。含四次旧程序共 54 次收回全部内存并释放 VMID。
- R176f \(records/2026-12-27-r176f.md\) 109 次完成退出、重置、收回 2 MiB 内存和释放 VMID。轮询标志和来宾内存模式分离。
- R176e \(records/2026-12-27-r176e.md\) 16 KiB 主机上使用 4 KiB 来宾页，区分特权监控程序、只读输入和程序、可写输出与栈。109 次均释放 VMID 并收回 2 MiB 共享区。
- R176d \(records/2026-12-27-r176d.md\) 固定来宾监控程序 488 字节，程序最多 32 KiB，输入和输出各 16 KiB。RM 确认收回 2 MiB 共享区后才复制结果。客户程序和来宾监控程序共用平坦地址空间，仅运行可信程序。
- R176c1 \(records/2026-12-27-r176c1.md\) 复用两个 614400 字节的 YUY2 区，逐帧做缓存同步。一组内首帧和后续各帧完整对比，RAW10 保护区完整，未遗留映射。
- R176b \(records/2026-12-27-r176b.md\) 100 次独立来宾的 2 MiB 共享内存及 VMID 全部收回。相机 1152 次行标记覆盖，保护区完整。
- R176a1 \(records/2026-12-27-r176a1.md\) 两块 3264×2448 RAW10 缓冲经 SID 0x1c00 输入，完成后按 FIFO 顺序重排。14 轮 guard=0、held=0。
- R176 \(records/2026-12-27-r176.md\) 2 MiB 来宾内存内的输入输出各 4096 B。100 轮共 102400 字通过逐项比对，无待回收内存或 VMID。
- R175z1 \(records/2026-12-27-r175z1.md\) Gunyah RM 共享并回收 16 KiB 页与 2 MiB 来宾内存，执行后 held=0、pinned=0、pending=0。未收到回收确认时继续保留分配。
- R175y \(records/2026-12-27-r175y.md\) Camera SID 0x1c00 used Apps-SMMU bank 73, slot 113. Each of two frames used 2440 4 KiB PTEs with 120 unmapped pages before the next slot. A 6400 B trailing fill stayed intact on both. No retained mappings, GFSR=0.
- R175x \(records/2026-12-27-r175x.md\) Only the current VM information area and two queue endpoints are used. VMID release passed 14/14 cycles. No guest RAM was lent or shared.
- R175w \(records/2026-12-27-r175w.md\) Mapped the 4096-byte Gunyah info area read-only for the current VM. RM descriptor owner 3 id 0 is present. No firmware FDT handoff was needed to obtain queue geometry.
- R175r \(records/2026-12-27-r175r.md\) MIL lowering can transfer constants to the graph. The graph owns 14 slabs totaling 1412497408 B. 4312 projections in the sixteen-step run required no recurring weight copies. Peak sampled daemon RSS was 2593.58 MiB.
- R175q \(records/2026-12-27-r175q.md\) Up to 14 immutable slabs per stream, one outstanding vector. Release waits for the RPC worker. The 9604 tg16 projections used 37 calls and no repeated weight copies. Additional model storage remains 1585446912 B.
- R175p \(records/2026-12-27-r175p.md\) Recycling still requires successful native release and zeroing. A private gap probe used eight pinned objects, with 4286 remap handoffs and no preparation failures. FastRPC and accepted ANE evaluations refresh a transient memory vote.
- R175o \(records/2026-12-27-r175o.md\) HTP0 model buffer 1512 MiB plus 1585446912 bytes in 14 packed slabs. No repeated weight copies during 9604 tg16 projections. Fixed DDR floor reached 5333000 kHz, then automatic mode restored.
- R175n \(records/2026-12-27-r175n.md\) Fourteen immutable imports of page-aligned slabs hold 1585446912 additional bytes. Released before model destruction. Weights are packed once with no expansion of the 18-byte Q4\_0 blocks.
- R175m \(records/2026-12-27-r175m.md\) After successful native mapping destruction, at most eight private auxiliary backings can be remapped and cleared for the originating task, thread and connection. The extended run logged 32928 remaps, 32932 deliveries and zero preparation failures.
- R175l \(records/2026-12-27-r175l.md\) A task, thread and IOSurface connection may prepare up to four fresh named allocations of at most 4096 B, each delivered once. Observed 66756 deliveries out of 66822 advance allocations during the short runs and comparison groups.
- R175j \(records/2026-12-27-r175j.md\) The negotiated request and per-slot replies fit in the existing page padding. The payload, mapping size and normal IOKit wait path are unchanged.
- R175i \(records/2026-12-27-r175i.md\) Seven of eight FP16 matrices use lossless 12-bit packing. This cuts LM projection weight traffic by 21.875 percent and retains 517128192 extra bytes during the session. The eighth matrix stays in FP16.
- R175h \(records/2026-12-27-r175h.md\) A negotiated extension of the existing relay passes one input and up to eight outputs, each at most 32 KiB. Each owner holds at most sixteen small surface references. Unmatched layouts use the existing I/O path.
- R175g \(records/2026-12-27-r175g.md\) Pinned eight 98500608-byte user allocations with input-only SMMU permissions. Ineligible tensors still use tiled DMA. All imports drained on idle.
- R156 enables VM16K \(ARM\_PGSHIFT=12, PAGE\_SHIFT=14, PAGE\_RATIO=4\) via 0019-baldur-vm16k.patch and updates 0017-baldur-outside-bank.patch for 16 KiB logical page adoption; live TB323FU verified hw.pagesize=16384, vm.pagesize=16384, hw.memsize=13941866496 \(\~13.0 GiB\), and 326656 outside pages adopted \(5.0 GiB\). See records/2026-12-25-r156.md.
- On y700g5-macos M2 the kernel ran with 13 GiB mapped and owned\_memory\_size = 0x200000000 \(8 GiB\). The baseline file confirms the high bank 0x8c0000000..0xc0000000 has no holes.
- The macOS override reserves low DMA windows at 0xb0000000 for Wi-Fi and 0xd0000000 for audio. The 8 GiB bootstrap range remains in the high bank.
- R18 and R19 entry 1 used window-auto=0 memory-outside=2. XNU added 4.984375 GiB from the high bank after bootstrap. sysctl hw.memsize reported 13941866496 bytes \(12.984375 GiB\).

### Completion criteria {#memory-completion}

- The DTS compiles and XNU boots with the documented carve-outs preserved and every declared DMA master reaches its buffer through the configured SMMU stream.

### Current limits {#memory-limits}

- Per-master DMA translation and isolation have yet to be measured. A successful root mount cannot validate the Wi-Fi, GPU or USB mappings.
- A trusted Linux guest uses 48 x 512 KiB. The default pool retains 24 MiB of host memory after the first successful run until explicitly disabled or rebooted.

### Next action {#memory-next_action}

- Check allocation and reuse during longer sessions and under competing graphics and decoder loads.
- Compare the UEFI map and ADT reservations for the exact image, then check each stream ID against observed DMA addresses.

### Evidence {#memory-evidence}

- `source`: [Allows XNU to adopt up to 5 GiB outside the bootstrap range on this 4 KiB page layout.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/patches/xnu/core/0017-baldur-outside-bank.patch)

## Storage and root {#storage}

`implemented`

Components: `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- UFS host ufshc@1d84000, PHY 0x1d80000, IRQ SPI 265, APPS SMMU SID 0x60, LUN 0 with 4 KiB logical blocks.
- Compare the device GPT to the selected profile before using the generated image. The two profiles use incompatible layouts.

### Configuration {#storage-configuration}

- The default iPadOS profile targets unixnu at LBAs 39216128 through 123871226 with 64 GiB of Data.
- The macOS 27.3 \(26C5035r\) override targets userdata at LBAs 5661480 through 123346687 with 128 GiB of Data. The kernel argument baldur-root-partition=userdata matches that target. Both layouts use 4096-byte LBAs.

### Procedure {#storage-procedure}

- Compare the resolved partition, block size and bounds to the test device. Check UFS link and read results before examining APFS mount messages and launchd.

### Development findings {#storage-findings}

- R173 links libBaldurCdsp.a in configs/baldur\_macos\_defconfig and extends the strictly read-only UFS ext4 extent reader \(BaldurUfsSuperExt4.c + BaldurPowerMgr.cpp\) to LUN 4 dsp\_a/b partitions \(baldur\_ufs\_read\_dsp\_fw\), live-verified auto-loading dsp\_b:/cdsp/fastrpc\_shell\_unsigned\_3 \(1,458,020 B\) in \~4 ms on TB323FU R173k alongside modem FAT16 cdsp\_dtb/cdsp allowlist reads. See records/2026-12-27-r173.md.
- R158 links libBaldurVideo.a in configs/baldur\_macos\_defconfig and adds strictly read-only LUN 0 super/vendor\_a liblp v10 + ext4 firmware reader \(BaldurUfsSuperExt4.c\), live-verified reading vpu40\_2v.mbn \(2474696 B\) in 4 ms alongside online boot\_b double-readback deployment. See records/2026-12-25-r158.md.
- R156 updates NativeUfs.cpp for VM16K \(4 KiB UFS DMA page geometry alongside 16 KiB logical pages\) and live-verified root APFS boot and 96 MiB online boot\_b update/double-readback under hw.pagesize=16384. See records/2026-12-25-r156.md.
- The local macOS image 4be16839ccac55da showed APFS mounting and launchd before the platform abort. This confirms progress past the mount stage for that image only.
- R18 expanded the existing APFS Data container from 128 to 430 GiB and retained the volume UUID. diskutil verifyVolume passed. On R19, /System/Volumes/Data still reported 430 GiB.

### Completion criteria {#storage-completion}

- The intended root mounts, the expected userland starts and a Data file persists over a clean reboot.

### Current limits {#storage-limits}

- The standalone macOS layout overlaps Android user data. Neither Data persistence nor the default iPadOS root has a matching full test log.

### Next action {#storage-next_action}

- Capture the root volume selection and mount result with the image hash on a clean build. Check Data persistence separately.

### Evidence {#storage-evidence}

- `source`: [Defines separate target partitions for the default and override profiles.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/board.toml)
- `source`: [Implements UFS access.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurUfs/NativeUfs.cpp)
- `source`: [Provides the macOS storage startup path.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurSourceStorage/SourceStorage.cpp)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- CSOT 1904 x 3040 dual-DSI panel. The GOP framebuffer uses 7616 bytes per row in a8r8g8b8 format at 0xfc800000 with a 0x2b00000 aperture.

### Configuration {#display-configuration}

- The macOS 27.3 \(26C5035r\) profile includes GOP and DPU archives. Both board.toml profiles request dpu-scanout=2. The tested R71 and R75 menus and R73 candidate specify dpu-scanout=1 in all four entries. Refresh-rate arguments describe requests only.

### Procedure {#display-procedure}

- Record the chosen menu entry and actual kernel parameters. Check the firmware menu, console output and desktop independently. Keep the framebuffer mapped write-combine.

### Development findings {#display-findings}

- R177p \(records/2026-12-28-r177p.md\) 内屏模式 3 息屏和恢复各 9 次，clean=2、post=8/8、bad=0，165 Hz 档实测 163.922 Hz，ur=0/0。未做光学验证。
- R177o1 \(records/2026-12-28-r177o1.md\) 内屏模式 3 息屏与恢复各 9 次，clean=2、post=8/8、bad=0，165 Hz 档实测 163.665 Hz，ur=0/0。光学未测。
- R177n \(records/2026-12-28-r177n.md\) 内屏模式 3 息屏和恢复各 13 次，含手动唤醒。clean=2、post=8/8、bad=0，165 Hz 档实测 163.844 Hz，ur=0/0。光学未测。
- R177m \(records/2026-12-28-r177m.md\) 内屏模式 3 息屏和恢复各 8 次，clean=2、post=8/8、bad=0，165 Hz 档实测 163.667 Hz，ur=0/0。光学未测。
- R177l \(records/2026-12-28-r177l.md\) 内屏模式 3、165 Hz 档实测 163.664 Hz，七轮恢复 ur=0/0。未测光学。
- R177k \(records/2026-12-28-r177k.md\) 内屏 165 Hz 档实测 163.954 Hz，模式 3、ur=0/0，光学未测。
- R177j \(records/2026-12-28-r177j.md\) 八次恢复均为模式 3、ur=0/0，165 Hz 档实测 163.834 Hz。光学未测。
- R177i \(records/2026-12-28-r177i.md\) 已解锁桌面移动窗口每秒交换从 165.026 到 165.006 次，40 组各 120 帧的旋转记录最大耗时 1.985 ms。睡后 165 Hz 档实测 163.665 Hz，ur=0/0。未测触控和光学闪屏。
- R177h2 \(records/2026-12-28-r177h2.md\) 四轮唤醒后内屏模式 3，165 Hz 档实测 163.666 Hz，clean=2、post=8/8、ur=0/0。光学未测。
- R177g \(records/2026-12-28-r177g.md\) 四轮定时唤醒后内屏 165 Hz 档实测 163.685 Hz，clean=2，post=8/8，ur=0/0。光学未测。
- R177f \(records/2026-12-28-r177f.md\) 四轮定时唤醒后内屏 165 Hz 档实测 163.666 Hz，ur=0/0。光学未测。
- R177e \(records/2026-12-28-r177e.md\) 四轮内屏 165 Hz 自动恢复，clean=2，post=8/8，ur=0/0。光学闪屏未测。
- R177d \(records/2026-12-28-r177d.md\) 三轮定时唤醒后内屏 165 Hz 档实测 163.858 Hz，clean=2，post=8/8，ur=0/0。播放器上屏帧率未测。
- R177c \(records/2026-12-28-r177c.md\) 内屏打开两条影片，同一个应用进程的驱动输入输出各增 721。上屏帧率未测。
- R177b \(records/2026-12-28-r177b.md\) 七轮唤醒内屏 165 Hz 档实测 163.778 Hz，clean=2、post=8/8、ur=0/0。
- R177a \(records/2026-12-28-r177a.md\) 三轮唤醒 165 Hz 档实测均为 163.666 Hz，ur=0/0。未测光学闪屏。
- R177 \(records/2026-12-28-r177.md\) 五轮唤醒内屏 165 Hz 档均为 163.666 Hz，模式 3、clean=2、post=8/8、bad=0、ur=0/0。
- R176z \(records/2026-12-28-r176z.md\) 内屏 165 Hz 档实测 163.971 Hz，模式 3 记录 9/9，clean=2、post=8/8、bad=0、ur=0/0。
- R176y \(records/2026-12-28-r176y.md\) 内屏 165 Hz 档读数 163.862 Hz，模式 3 唤醒 clean=2、post=8/8、bad=0、ur=0/0。
- R176x \(records/2026-12-28-r176x.md\) SS3 后内屏 165 Hz 档读数 163.665 Hz，模式 3 唤醒 clean=2、post=8/8、bad=0、ur=0/0。
- R176w1 \(records/2026-12-28-r176w1.md\) 165 Hz 档实测 163.709 Hz，模式 3 唤醒 clean=2、post=8/8、bad=0、ur=0/0。未测光学闪烁。
- R176v2 \(records/2026-12-28-r176v2.md\) 内屏 165 Hz 档读数 163.666 Hz，模式 3 唤醒 clean=2、post=8/8、bad=0、ur=0/0，未测光学闪烁。
- R176u1 \(records/2026-12-28-r176u1.md\) 接电唤醒 clean=2、post=8/8、bad=0，内屏 165 Hz 档实测 163.765 Hz，ur=0/0。
- R176t \(records/2026-12-27-r176t.md\) 待机模式 3，门控 8ff，唤醒 clean=2、post=8/8、ur=0/0，165 Hz 档实测 163.666 Hz。
- R176r \(records/2026-12-27-r176r.md\) SS3 后 165 Hz 档测得 163.664 Hz，模式 3，clean=2、post=8/8、ur=0/0。
- R176q1 \(records/2026-12-27-r176q1.md\) SS3 后 165 Hz 档测得 163.761 Hz，clean=2、post=8/8、ur=0/0。
- R176p1 \(records/2026-12-27-r176p1.md\) 唤醒后 165 Hz 档测得 163.961 Hz，clean=2，post=8/8，ur=0/0。
- R176o \(records/2026-12-27-r176o.md\) 三轮均恢复 165 Hz 档，采样 163.665 Hz、clean=2、post=8/8、ur=0/0。光学未测。
- R176n \(records/2026-12-27-r176n.md\) 待机模式 3，接电 SS3 后 165 Hz 档采样 163.789 Hz，clean=2、post=8/8、bad=0、ur=0/0。光学未测。
- R176m \(records/2026-12-27-r176m.md\) SS3 后 165 Hz 档，采样 163.884 Hz，ur=0/0。
- R176l \(records/2026-12-27-r176l.md\) 两次 AV1 验收后内屏均为 165 Hz 档，采样 163.667 和 163.884 Hz，ur=0/0。
- R176k1 \(records/2026-12-27-r176k1.md\) 内屏模式 3，接电 SS3 后 165 Hz 档采样 163.796 Hz，ur=0/0。未测光学闪屏。
- R176j \(records/2026-12-27-r176j.md\) SS3 后内屏模式 3、165 Hz 档、采样 163.872 Hz、ur=0/0。光学未测。
- R176i \(records/2026-12-27-r176i.md\) 唤醒后内屏模式 3、165 Hz 档，采样 163.666 Hz，clean=2、post=8/8、bad=0、ur=0/0。光学闪屏未测。
- R176h \(records/2026-12-27-r176h.md\) 内屏 165 Hz 档恢复，ur=0/0。光学闪屏未测。
- R176g \(records/2026-12-27-r176g.md\) SS3 前后各 5 次 mode=3 唤醒，clean=2、post=8/8、ur=0/0，十个旋转窗口中位数 1718 至 1827 µs。光学闪屏未测。
- R176f \(records/2026-12-27-r176f.md\) SS3 恢复 165 Hz 档，内屏 clean=2 post=8/8 ur=0/0。光学闪屏仍未测。
- R175t \(records/2026-12-27-r175t.md\) R175t4 resumed in the 165 Hz mode with measured 163.752 Hz, two clean frames, 8/8 post checks and ur=0/0. Optical flicker remains unmeasured.
- R175s \(records/2026-12-27-r175s.md\) Four timed resumes and one panel-only cycle restored 165 Hz with 20 successful DCS commands and zero errors. Timed wakes had two clean frames, 8/8 post checks and ur=0/0. Optical flicker remains unmeasured.
- R175p \(records/2026-12-27-r175p.md\) Ten mode-3 wake events all had clean=2 post=8/8 ur=0/0. Last five showed gated=8ff then run=8ff at 165 Hz and first-window p50 under 2 ms. An earlier follow-up window hit 8024 us. Optical flicker unmeasured.
- R175l \(records/2026-12-27-r175l.md\) Five mode 3 cycles returned clean=2, post=8/8 and no underrun. The last rotation median was 2006 us and missed the two millisecond target. No optical observation.
- R175j \(records/2026-12-27-r175j.md\) Five internal-panel mode 3 cycles gated all nine clocks, with two clean frames, eight post frames and no underruns. Four new rotation windows had medians below 2 ms. The fifth had no fresh sample within the observation period. Optical flicker remains unverified.
- R175h \(records/2026-12-27-r175h.md\) All five mode 3 wakes recovered 165 Hz with no underruns. Two first-window rotation medians exceeded 2 ms. Optical flicker remains unverified.
- R175f \(records/2026-12-27-r175f.md\) Dual LP FIFO packets and status acknowledgement restored two clean frames on ten wakes. No underruns. Four first rotation windows exceeded 2 ms. Optical flicker remains unverified.
- R175b \(records/2026-12-27-r175b.md\) Mode 3 restored nine clocks and 165 Hz without underruns. DSI status already read 0x2000 after reset and 0x2008 with video. Zero clean pairs passed the wake gate. A first 1436 us rotation median does not establish sustained recovery.
- R173 hardens BaldurDpu13.cpp MMIO accessors \(rd/wr\) to explicit non-writeback ARM64 inline asm ldr/str \(W01 gate\) so Gunyah EL2-trapped SMMU/display accesses never emit writeback forms, deployed live on TB323FU R173k. See records/2026-12-27-r173.md.
- R172b / R172c implements and promotes SM8850P dual-DSI v2.10 true hardware display standby Stage 1D to boot default \(BaldurDisplayStandbyProto.h, BaldurDpuDisplay.h, BaldurDpu13.cpp, hw.baldur\_disp\_standby\_mode=3, rollback baldur-disp-standby=0..2\): sends LP DCS 0x28/0x10 over VM16K-aligned 0xD0070000 WC DMA \(replacing ARM64 dc zva \_bzero with volatile uint64\_t zero loop + dsb sy\), stops INTF2-&gt;INTF1 and DSI video engines, gates all 9 running Kaanapali DISP\_CC leaf branches \(pclk0/1, byte0\_intf/1\_intf, byte0/1, esc0/1, vsync: 0x08000001 -&gt; 0x88000000 CLK\_OFF=1\) plus DISP\_CC\_MISC\_CMD BIT\(4\) MDP HWCG while leaving AON 0x8010 / AHB 0x80C4 / MDSS\_GDSC / INT2\_GDSC untouched, and wakes in exact reverse order with Patch 0065 LPM 60-&gt;120 Hz guard. Live TB323FU verified 7/7 consecutive sleep/wake cycles across R172b+R172c \(28/28 LP DCS commands, 5/5 9-branch clock-gate cycles gated=0x8ff run=0 misc=0x10, err=none, fsr=400 0 SMMU faults, ur=0/0 across Normal 165 Hz and LPM 60 Hz round-trips\). See records/2026-12-27-r172.md.
- R167 splits hw.baldur\_drag WindowServer queueing into single-job class=2 vs multi-job class=3 in GopDisplaySupport.cpp / BaldurA840Core.c and verifies 165.00 FPS panel-rate regression \(two-moving 165.00 FPS / panel 165.01 Hz, p50=6.05 ms, max=7.48 ms, late=0, missed=0/0, ur=0/0, presents=10/latches=10\). See records/2026-12-26-r167.md.
- R166 splits bankBackLocked\(\) under the shared Apps-SMMU lock in BaldurDpu13.cpp \(eliminating 4 unlocked DPU teardown sites and registering BALDUR\_SMMU\_OWNER\_DPU reservations\) and adds BALDUR drag class=0/1/2 pre/ahead/own/post\_us rotation timing telemetry in GopDisplaySupport.cpp. Live TB323FU unlocked panel-rate verified 164.96-165.05 FPS \(p50=6.06 ms, max=7.45 ms, late=0, 600/600 &lt;7 ms, ur\_raw\_total=0/0\), hw.baldur\_drag=1 logged class=0 n=590 bw11=590/590 pre/ahead/own/post\_us=820/0/837/47, and hw.baldur\_dpu\_layers presents=13/latches=13. See records/2026-12-26-r166.md.
- R165 implements stock fixed-clock \(1.30049 GHz\) dual-DSI + DPU 13.0 dfps\_custom refresh switching \(BaldurDpuProto.&\#123;h,c&\#125;, BaldurDpu13.cpp, BaldurHardware.h; 165/144/120/90/60/30 Hz with read-only ABL census, pre-trigger scanline guard, dfpsCommitBusy external-DP isolation, 500 ms frame-count/underrun rollback watchdog, and hw.baldur\_dpu\_timing/dfps\_status/refresh\_hz sysctls\), publishes 5 native built-in panel modes \(165/144/120/90/60 Hz, default fixed 165 Hz, opt-in baldur-promotion=1 OFF by default\) + 256B DisplayID 2.0 Type VII EDID \(BaldurPanelModeData.h, BaldurPanelModes.inc, build-baldur-gop-display.py\), and enables dynamic hw\_pace=1 + dynamic 60 Hz scanout wait budget + 8 ms display GPU preboost in GopDisplaySupport.cpp. Live TB323FU verified ABL census cal=1 bad=0x0 W=254 D=159, boot directly to 165.007 Hz \(ur=0/0, rb=0, hw\_pace=1\), CGDisplaySetDisplayMode 5/5 err=0 across 165-&gt;144-&gt;120-&gt;90-&gt;60-&gt;165 Hz \(143.994/119.756/89.822/59.878/165.007 Hz, WindowServer &amp; baldur-rotate PIDs unchanged\), check151 panel-rate 165.00-165.01 FPS \(two-fixed/two-moving/base-restored, p50=6.05 ms, max=7.61 ms, late=0, over16\_7ms=0, missed=0/0, 600/600 swaps &lt;7 ms, swap 4.77 ms, rotate 1.04 ms / max 1.15 ms -90.1%\), 60 Hz check 60.00 FPS \(59.996 Hz\), and display sleep/wake retaining fixed 165 Hz. See records/2026-12-26-r165.md.
- R164 hardens BaldurDpScanout.inc / BaldurExtModes.inc / BaldurExtSwap.inc \(R15/R16 zero-copy &amp; mode guards, verified by check-baldur-dp.py --sanitize\) and diagnoses internal panel low-FPS feel on TB323FU \(ABL 120 Hz vs vsync=165 disabling hw\_pace=0, swap 7.30 ms avg &gt; 6.06 ms, GPU idling at 222 MHz / bw=1\) after extracting stock dtbo\_a.img dfps\_custom 165 Hz fixed-clock timing table for R165. See records/2026-12-26-r164.md.
- R163 hardens BaldurDpu13.cpp \(INT2 GDSCR/SMMU/teardown/lock-init guards\) and BaldurOverlay.inc / build-baldur-gop-display.py while promoting scripts/org.unixnu.baldur-rotate.plist to BALDUR\_ROTATE\_QOS=interactive \(live ps pri=48\). Live TB323FU verified CursorPlane=1 active \(presents=8/latches=8, fault=0\), AC panel-rate 119.97-120.10 Hz and Battery panel-rate 119.96-120.06 Hz \(over16\_7ms=0 across two-fixed/two-moving/base-restored, missed=0/0, gpu\_errors=0\). See records/2026-12-26-r163.md.
- R162 cures R161 invisible mouse cursor + screen flicker while activating live DPU 13 hardware cursor + 4-layer compositing \(CursorPlane=1, IOMFBNumLayers MaxNumLayers=4 FullFrameRequired=Yes\): GopDisplayStart.cpp publishes CursorPlane=1 \(reclaiming BaldurOverlay.inc Layer 1 hardware cursor on DMA0/1/4\), fixes active-layer stale-slot retention and partial-L0 handling, and preserves BaldurDpu13.cpp LM0/LM1 center-seam blending + active-cursor en=2 EBUSY guard. Live TB323FU verified real 128x128 Layer 1 hardware cursor across center seam \(presents=592, latches=592, extra\_only=232/240 = 96.7%, active\_pipes=3/10, l0-partial-rej=0, fault=0, drop=0, ur\_raw\_total=0/0, GPU rotate offers=27121 completed=27120 failed=0, panel-rate 119.94-120.31 Hz with Battery over16\_7ms=0 across all 4 phases\). See records/2026-12-26-r162.md.
- R160 implements DPU 13 4-layer hardware compositing \(VIG0/1 base + DMA0/1 + DMA4 + DMA5/INT2 overlay planes, hw.baldur\_dpu\_layers\_en=1 armed default, =2 live 10-frame transparent flip self-test\) and cures R160b cursor-on-Layer-0 flicker/freeze by preserving FullFrameRequired=True + Layer 0 full-frame guard in BaldurOverlay.inc / GopDisplayStart.cpp. Live TB323FU verified 10/10 4-layer hardware flips with clean unstage \(presents=10, latches=10, disables=1, max\_layers=4, 0 faults/underruns\), steady 119.96-120.07 Hz panel-rate \(over16\_7ms=0, over48ms=0, gpu\_errors=0\), 200-step cursor sweep \(0 stuck/scaled/SwapWait\), and display sleep/wake \(baldur-rotate frames=960 failed=0\). External PG27UCDM 4K120 coexistence awaits reconnect. See records/2026-12-26-r160.md.
- R159 adds opt-in tb-zc-relbuf-split while keeping tear-free held-zc default in BaldurExtSwap.inc; live PG27UCDM 4K120 mode=2 zero-copy measured flush=453 us / copy=126 us / over=0 / phase=120/120 with zero flicker or underruns. See records/2026-12-26-r159.md.
- R158 cures external 4K120 zero-copy mode=2 flicker \(B1-B5: VFP=0 unsafe-line flip guard zc\_guard=22, 2-thread dc cvac 286-290 us with pre-clean slot\_ready check, latch-before-queued ordering, reentrant clear/blank guard, SMMU TCR TG1=4K\), hardens display standby/tb-vbl=2 \(gDpu.gccDispAhb + tbEnterPanelStandby\), and adds DP direct 4K120&lt;-&gt;4K60 switching \(directRequest=11\) + proportional system mirror scaling. Live PG27UCDM 4K120 verified 1492 mode=2 zero-copy flips \(copy 76-78 us, GPU busy 33-35% -&gt; 29.7-30.3%, setFrameOrigin p99 halved, 0 faults/underruns, cb=75 coexisting with Iris VPU cb=76; user visually confirmed mode=2 completely flicker-free\), 5/5 sleep/wake cycles \(failed=0\), repeated direct 4K120&lt;-&gt;4K60 switches \(20.52 ms, 0 rollback, 25 modes\), and macOS system mirror + restore \(rc=0/0\). See records/2026-12-25-r158.md.
- R157 hardens external 4K120 zero-copy \(mode=2\) with full-page 64-bit physical address hashing \(baldur\_dpu\_zc\_hash\_pages\), shown\_slot same-slot rejection \(zc\_same fallback to static double buffer\), and BaldurExtSwap.inc blank/Dropped/\!tbExtWaitLatchSeq lifetime guards. Live PG27UCDM 4K120 4-round ABBA plus desktop browsing logged 5044 zero-copy flips \(zc\_hits=5041, zc\_misses=3, zc\_same=0, faults=0, dp\_under=0; mode=2 85.17-91.01 Hz vs mode=1 99.51-106.85 Hz due to deferred swapchain slot hold\), but user still observed an occasional flash, so live tablet reverted to flicker-free mode=1 for R158 cache-maintenance/dual-DMA investigation. See records/2026-12-25-r157.md.
- R156 adapts BaldurDpu13.cpp for VM16K \(4 KiB SMMU L3 leaves vs 16 KiB logical pages\) and adds deferred zero-copy relbuf in BaldurExtSwap.inc gated on baldur\_dp\_external\_latched\_seq\(\) &gt;= baldur\_dp\_external\_submit\_seq\(\). Live PG27UCDM 4K120 4-round matched ABBA verified CB76&lt;-CB2 takeover under VM16K, cut mode=2 latch\_us by -75% \(\~7.04 ms -&gt; 1.50-2.10 ms\) across 6775 zero-copy flips \(0 faults, 0 underruns\), and eliminated popup bleed-through; user observed a residual brief lower-half flash in mode=2, so live desktop was reverted to flicker-free mode=1 \(confirmed flicker-free by user\) while R157 fixes the remaining edge case. See records/2026-12-25-r156.md.
- R155 implements default-off runtime DPU13 SID 0x0800 SMMU takeover/revert \(hw.baldur\_dpu\_ext\_smmu=0/1/2, hw.baldur\_dpu\_ext\_smmu\_stats\) and 4-slot LRU zero-copy IOVA cache \(0x40000000..0x47FFFFFF\). Device-verified on TB323FU + PG27UCDM 4K120: asleep EIO guard, awake CB76&lt;-CB2 live switch/revert/re-arm with 0 faults and 0 blanking, 5160 zero-copy flips \(zc\_hits=5154, zc\_misses=6, dp\_under=0\), matched ABBA copyUs \~1204 -&gt; \~260 us \(-78.4%\) at 120.04 Hz, and active-scanout 2-&gt;0 EBUSY interlock. User-observed mode=2 subtle flicker/popup bleed-through \(100% gone on mode=1\) was root-caused to immediate relbuf in BaldurExtSwap.inc:532-540 and queued for deferred latch retirement in R156. See records/2026-12-25-r155.md.
- R154 hardens DPU13 SMMU/layering/flip infrastructure \(0x200000 SMMU map, bypass+translation SMR lookup, dynamic IDR2.OAS TCR2, L1\[1\] 0x40000000 slots preserving full 2 GiB L1\[2..3\] identity, conflict-free 0xFDE20000 cursor aperture, pure-C triple-buffer panel flip state machine, BaldurOverlay &amp;BGA/second-plane fixes\) and captures live Y700 SID 0x0800 census \(SMR2 -&gt; CB2, id2=0x5211, free CB78, VIG0/1 fc800000\); PG27UCDM 4K120 locked 120.00 Hz across 4920+ flips \(dp\_under=0\) under R150 full150 NativeMetal V2. See records/2026-12-25-r154.md.
- R153 adds segmented 200 us non-busy external DP latch wait \(tb-dp-latch-seg=0 rollback\) and two-phase modeset publish/post-flip routine AUX check in runDesktop\(\). Verified on host \(15/15 ASan/UBSan\) and live PG27UCDM 4K120 \(21.28 ms handoff, latch\_us 4318 us single-ext / 4588 us dual-4K120 vs 4946-5149 us on R152, dual panel\_per\_s 99.60/s +9.04%, dp\_under=0, dp\_per\_s 81.06 Hz\). See records/2026-12-25-r153.md.
- R152 device-verified DPU13 Phase-0 census \(VIG0/1 boot=fc800000 current=fc800000, SID 0x0800 SMR1 S2CR=2 CB2 S1\_BYP\) and 36,478+ 4K120 external DP latches with dp\_under=0 after fixing the R151 AUX GO-bit stall; 8-round dual-4K120 ABBA/BAAB raised panel swaps +5.42% under joint 7/1/1 while external latch rate remained flat \(83.88 vs 83.59 Hz\). See records/2026-12-25-r152.md.
- R151 adds mdssClocksAlive\(\) guards, extOwnedByDp ownership tracking, sleep/wake backlight alignment, baldur\_dpu\_dp\_vblank\_abs\(\), opt-in pacing/probe switches \(tb-hw-pace=1, tb-vsync-probe=1, tb-primary-async=1, tb-vbl=2\), RGhA half-blit, opaque 0xff000000 pillarbox fill, and split gpu\_us/slot\_us external wait counters. Passed 14/14 ASan/UBSan cases in scripts/check-baldur-dp.py and deployed on Y700. See records/2026-12-25-r151.md.
- R73 secondary path included in R75, host replay only. Reject incompatible secondary requests without withdrawing pending planes. Skip untouched primary identifiers in validation, tracing and direct lookahead. The daily menu keeps the external display path. See records/2026-12-25-r73.md.
- R57 and later macOS images run touch and external hotplug together. Keep the separate DPU overlay entry for manual tests. Query the active display mode, point scale and monitor independently.
- R61 compares external-window with and without a window shadow. Correlate each run with complete DP latch batches and the WindowServer submission profile. Use metrics for unattended sampling. The visible HUD has its own compositor cost.
- R47 normal profile. Dual DSI manual overlay latched the first slot plus nine alternating updates on both halves with zero rejects. Removal cleared both addresses in 8269 us. Display link callbacks at 164.82 per second do not prove a physical 165 Hz scan rate.
- R47 keeps the pattern alive to the next INTF0 vertical blank after slot zero latches. If sync stays absent with equalization intact, a single retrain can start INTF0 without a pattern. Require RX sync across distinct frames.
- R46 replaces the live P0 cut with acknowledged idle, INTF0 slot latch, a new SEND\_VIDEO edge and two consecutive RX sync samples across advancing scanout. The 1080p120 and 1440p60 modes require an exact EDID match on HBR2 x2. Manual plane-flip checks both DSI counters and active DMA addresses. Cursor advertisement expires after 15 seconds. R46 kept internal rotation running. The sink confirmed sync during TPG only.
- Local boot image b1051d1ff14ed438 displayed the macOS desktop with dpu-scanout=1. The screen responded to the power button. An earlier dpu-scanout=2 attempt left the screen black.
- The previous iPadOS archive audit found 168 IOService slots and 211 legacy slots. The macOS fixture uses a different base prefix, so the build script checks relative slots.
- R5 published 1904x3040 and ran WindowServer with NativeAdrenoMetal. The operator reports slow icon loading and low frame rate. The icon-cache generation job exited successfully and its recorded GPU build digest matched the installed bundle.
- R6 booted into landscape on TB323FU. The operator confirmed correct tap positions. The GOP remains in panel orientation and the desktop is rotated during the copy. Display timing arguments match R5.
- R6 reported 3040x1904 via IORegistry. Three active windows of 19, 8 and 33 CPU copies averaged 47420, 60890 and 55148 microseconds per copy. These measurements exclude GPU fence waits and include the keyboard overlay when visible.
- R7 at 1520x952 points and 2x backing reduced desktop writes using tile comparisons but still showed 60-74 ms copies in multiple active intervals. R8 offers tb-land=2 for a 1520x952 source upscaled 2x during rotation. The keyboard stays at full physical resolution.
- R9 removed downsampling from all entries. The tablet reports 1520x952 points at scale 2. UI surfaces are 3040x1904, stride 12288, scaled=0. Three busy periods averaged 36.1, 35.4 and 34.3 ms for CPU rotation and writes.
- R10 integrates the framework NativeGOPPresenter and a Metal compute client for whole BGRX frames. It uses the original CPU path without a client, for overlays, nonzero plane offsets, gamma conversion and unsupported formats. Boot entry 2 does not start the presenter.
- The first R10 fast drag completed 480 transfers, zero failures and zero abandoned frames. The last three groups of 120 averaged 3132, 2932 and 2691 us from userspace receipt through completion. This excludes swap acquisition and is not display FPS. The physical stride was 7616 bytes and the source stride was 12288 bytes.
- The launchd job org.unixnu.baldur-rotate took over after the interactive test ended. Its executable is /Library/UniXNU/baldur-rotate, with stderr at /var/log/baldur-rotate.log. Boot entry 6 on R11 leaves the presenter off.
- R10 logged 1680 completed transfers, zero failed and zero abandoned before reboot. R11 uses the identical kernel and selects immediate dragging in entry 1 and held dragging in entry 2.
- R19 entry 1 used tb-land=3 and dpu-scanout=1. The GPU rotation log reached 8640 completed transfers with zero failures or abandonments. These counters measure copies only.
- R31 used both DSI counters and an interrupt vote when a frame boundary was still pending. Its first 30 votes saw 30 edges without timeouts. In one busy 600-swap window, 584 passed immediately and 16 requested an interrupt. The window lasted 6144 ms versus 4983 ms in a prior R30 run.
- R33 matched CTL0 and LM0/1 with two 952-pixel VIGs at stage 5. The compositor reported MaxNumLayers=2. An explicit DMA test latched once after wake, followed by a disconnect without a confirmed detach. After reboot into the same profile, all 403 foreground Metal submissions finished and the user saw the moving foreground over a static background. The extra request counter was still zero.
- R34 tested an independent 384x256 cyan/orange layer twice. DMA0/1 on stage 6 crossed the dual-DSI boundary above a moving card. Both tests restored the original mixers and passed readback in 7.039 and 7.033 ms. The user confirmed visual stacking and removal. In two 5000 ms samples each link advanced exactly once per swap for 600 swaps.
- With MaxNumLayers=2 the fullscreen Space ran 624 base and 368 foreground submissions. An edge-to-edge 3040x1904 borderless case ran 523 and 314. Both completed, but neither produced an additional display surface. The boot default and the final running declaration are one layer.
- R60 NativeMetal trial, 3840x2160 120 Hz 2x. Two runs with only the external Metal animation sustained 119.99 and 119.92 DP latches/s. Two simultaneous animations sustained 108.10 and 108.36 external latches/s. Ordinary AppKit window movement in the same session produced only 69.40 and 67.66 with shadows, 71.59 and 72.05 without.
- R54 established 4K120 at RGB 6 bpc over a four-lane direct link. R53 confirmed 1440p120. Timings depend on EDID and negotiated bandwidth.
- R47 PG27UCDM. Ten of eleven scanout attempts synced. Three card trials completed nine flips each and six 60 s desktop trials passed 120 checks each. One session was interrupted by HPD low, another timed out while waiting for blanking. All eleven restored 67 words. Monitor read 120 at 1080p120. The confirmed GPU window latched 2873 flips in 60 s including idle time.
- R46 on PG27UCDM. Five 1080p60 handoffs plus one each at 1440p60 and 1080p120. All 14 initial and retry samples reported a new source video event. Receiver sync stayed low until timeout. All seven first slots latched and all 67 configuration words were restored each time. No desktop trial followed.
- R45 on PG27UCDM, same attachment throughout. Four mirror handoffs saw 0x77 lane lock and alignment without receiver sync. The fifth acquired sync in 740 us and displayed the unlocked desktop. In 60 s there were 1647 flips, 120 successful sink checks, no sampled underrun and 67 restored words. The intervening two-card control passed 18 of 18 checks.
- R44 had three good link status reads, yet INTF0 never started because framesPrepare rejected the shared host. R45 admits the shared diagnostic when power votes, HBR2 x2 and overlay mode 1 are present. A simulated transition reproduced R44 and exercised R45 on both isolated and shared paths.
- R43 on PG27UCDM first lost receiver sync during handoff while both lanes stayed locked. A second request without unplugging produced a visible lock screen, 934 flips and 120 good checks over 60 s. Both attempts retired CTL1, restored 67 words and left the panel active. R44 bounds initial receiver settling to 300 ms and separates mapping, cache maintenance, copy and flip timings.
- R42 PG27UCDM alternated two visible Y700 cards. All ten latched addresses matched with no sampled underrun. Despite 67 restored words matching, CTL1 FLUSH remained 0x81020400. R43 adds START after flushing the disconnected CTL, waits for retirement and checks the panel. It provides an explicit, bounded 60 s 1080p60 mirror experiment. It does not advertise another macOS desktop.
- R42 isolates an optional 1080p60 DMA2 / LM4 / PP4 / INTF0 trial behind the diagnostic stream. It checks the live address and frame count for each CTL1 flip, snapshots 67 configuration words and checks the internal scanout after teardown. It does not register a second display.
- The R41 backlight service forwards a separate BaldurDpPattern value of 1 to the isolated link worker. It cannot promote the normal entry or schedule work during an existing run.
- R40 samples the CTL and interface ownership registers when the test pattern clock is active. The reported candidate is a read-only observation of CTL1, DMA2, LM4, PP4 and INTF0. No extra scanout or framebuffer is registered. PD2706 samples at generations 11 and 14 found CTL1 inactive, PP selectors f/0/1 and no DP0, DMA2 or LM4 owners.
- Optional dpu-overlay=3 requests cursor support after a transparent split-plane attach and checked restore before display registration. The driver uses the update mask for cursor-only swaps and clips unscaled BGRA rectangles before rotation. R38 registered two layers and both cursor capability flags, then the lock screen went black on two boots including one with no peripherals. No independent cursor submission was confirmed. R39 changes only the normal menu parameter to mode 2. With MaxNumLayers=1 the operator could use the desktop again. In one 600-swap window both DSI counts advanced by 600 in 5000 ms. Both VIG addresses and their current-address readbacks were 0xfc800000 at startup. The flip count remained zero.
- R35 entry 1 reached the interactive landscape desktop with one published layer and on-demand display interrupts. The GPU observer sampled pending writes before offering frames to the rotation service. These samples did not change buffer retention or swap retirement.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors through GOP, then the OS console/boot UI renders and backlight/brightness control works.

### Current limits {#display-limits}

- The internal panel uses two 952-pixel halves. R175p verified clean dual-link status and ten wake windows at the 165 Hz setting. Optical flicker, automatic UI detachment and rotation-target page flips remain unverified.

### Next action {#display-next_action}

- Keep internal display standby mode 3 and verify first-frame latency and flicker independently of controller counters.
- Match the pre-rotation samples to the submitted frame and completion on both interfaces. Verify two-sided latch and rollback before reusing a scanout buffer. Keep MDSS reads gated on active display clocks.

### Evidence {#display-evidence}

- `source`: [R46 full-rate timings, HBR2 pair TU values and mirror layouts.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurUsbDp/BaldurDpVideo.h)
- `source`: [Implements the board DPU path.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurDpuDisplay/BaldurDpu13.cpp)
- `source`: [Builds the GOP archive and validates the display interface against the OS fixture.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/build-baldur-gop-display.py)
- `source`: [Provides the early and late legacy display probes.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurGopDisplay/GopDisplayProbe.cpp)
- `source`: [Defines the launchd job for the separately installed GPU rotation client.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/org.unixnu.baldur-rotate.plist)

## Input {#input}

`implemented`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- The NT36536 uses SPI19 on QUP4 SE0, IRQ GPIO 158, reset GPIO 66 and firmware/novatek\_ts\_fw.bin from the board's vendor firmware.
- Volume up uses TLMM GPIO 101. Power and volume down use PMK8850 PON. Use TLMM at 0x0f100000 on TB323FU. Reads at 0x0f000000 can reset the board.

### Configuration {#input-configuration}

- The macOS override builds BaldurTouch and BaldurHidInput. touch=0 disables both touch and the button worker.
- With touch=1 touch-panel=1 the panel sends direct contacts to macOS. Use the system Accessibility Keyboard for login or attach a physical USB keyboard.
- Use tb-land=3 for the tested reverse landscape orientation at 3040x1904. The physical GOP stays 1904x3040.
- Both normal and verbose modes publish a display-bound Touch Screen \(13,4\). The standalone pen and hardware buttons retain separate report descriptors. Finger input has no pointer emulation or volume-key mode switch.

### Procedure {#input-procedure}

- Check the SPI19 clock mask, chip ID, host-download result and touch reports separately.
- With touch=1 touch-panel=0, verify power and volume keys without starting SPI19 or creating touch, pen or scroll HID services. With touch-panel=1, check the first contact and HID return code.
- Capture SPI clock state, firmware transfer, controller ID and first contact frame. Test the physical keys separately.
- Compare the event service displayUUID with the built-in IOMFBUUID. Check BaldurDirectFrames, BaldurDirectFailures and BaldurDirectMaxContacts alongside one-finger scrolling, title bar dragging, pinch, rotation, switching spaces and releasing fingers in different orders.

### Development findings {#input-findings}

- R177e \(records/2026-12-28-r177e.md\) PON\_HLOS 电源键在电平和锁存均低后接受新的第 7 位锁存，过滤旧锁存。四轮定时唤醒读数正常，未测实按。
- R177b \(records/2026-12-28-r177b.md\) PON 和霍尔采样周期可调。七轮均由定时器唤醒。较长间隔可能漏掉短按，尚未实测按键。
- R168b / R169 adds manual-summon BaldurTouchKeyboard.app \(floating 96x40 pill, full macOS layout, resizable, zero auto-popup\) and fixes senseReq latch re-entry + pen proximity-exit coordinate preservation in BaldurTouch.cpp / BaldurHidInput.cpp. See records/2026-12-27-r168b.md and records/2026-12-27-r169.md.
- R167 adds TouchBurst post-lift peak telemetry \(last\_hz / peak\_hz / last\_edge\_hz / last\_move\_hz / last\_avg\_dt\_us / last\_max\_dt\_us\) to hw.baldur\_touch\_status in BaldurTouch.cpp while retaining 330 Hz TLMM GPIO 158 rising-edge RAW latch default. See records/2026-12-26-r167.md.
- R166 cures 41.67 Hz single-finger drag stutter on the 165 Hz panel by implementing SM8850P TLMM GPIO 158 rising-edge RAW hardware latch \(INTR\_ENABLE=0, preserving \[31:5\], orig\_cfg=0x00000742-&gt;int\_cfg=0x00000756\), ACK-before-SPI 19.2 MHz GENI SE-DMA reads, 250 us active deadline wakeup at BASEPRI\_KERNEL+2, exact multi-contact deduplication, timed lift debounce, BatchInterval=0 / ReportInterval=4000, sleep restore / wake re-arm, and hw.baldur\_touch\_status + hw.baldur\_touch\_sense \(default 2, rollback touch-sense=0/3 or touch-raw-poll=1\) across BaldurNt36536.&\#123;h,c&\#125;, BaldurTouch.&\#123;h,cpp&\#125;, and BaldurHidInput.cpp. Live TB323FU user dragging proved 91.2% of real NT36536 pulses had already returned low before level polling \(edge\_cnt=3493, edge\_low=3185\), delivered hid=3192 / unique=3178 \(99.6%\) at spi\_us=91-100 / hid\_us=29 with 0 errors \(spi\_err=0, hid\_err=0, wdt=0, latch\_fb=0\), verified sleep restore / wake re-arm and runtime 2-&gt;3-&gt;0-&gt;2 mode switching, and was confirmed smooth by the user. See records/2026-12-26-r166.md.
- R165 decouples 20 ms coalesced GPU interactive preboost in BaldurTouch.cpp \(before HID publish\) and BaldurScmiCpufreq.cpp so touch gestures wake GPU clocks ahead of frame composition without starving touch delivery. See records/2026-12-26-r165.md.
- R156 updates BaldurTouch.cpp SPI19 DMA buffer mapping for VM16K \(4 KiB physical pages under 16 KiB logical pages\) and live-verified touch and hardware buttons under hw.pagesize=16384. See records/2026-12-25-r156.md.
- R151 cancels active contacts and pen on baldur\_screen\_state off \(baldur\_hid\_cancel\_pen\), replaces 500 Hz drag raw polling with a 24 ms fallback and 2x lift confirmation \(rollback touch-raw-poll=1\), fixes pt\[66\]==0x00 pen release and 2x pen coordinates, and pairs the 190x118 mm pen descriptor with displayUUID. Kernel compiled and linked; not yet deployed or device-verified. See records/2026-12-25-r151.md.
- The local macOS 27.3 \(26C5035r\) desktop build b1051d1ff14ed438 responded to volume and display buttons but did not respond to touch.
- On the macOS 4be16839 build SPI19 DMA initialized with cbcr=0 and the NT36536 probe returned 0 before a platform abort. This does not establish contact tracking.
- On R2 menu item 3 the operator confirmed absolute cursor tracking at macOS login and no reaction to taps. R3 uses mouse reports for clicks and dragging and a separate keyboard HID service for the overlay.
- R3 \(2817eecd454b8820\) reached macOS login. The operator saw the on-screen keyboard and confirmed a single tap for left click, a two-finger tap for right click and a long press for right click.
- On the R6 landscape desktop the operator confirmed tap position, window dragging in touch-mode=1 and a three-finger upward swipe.
- R10 uses a single signed 16-bit relative XY report and rebases at the last real contact on release. The operator confirmed that a held fast drag tracks the finger. Immediate motion in mode 1 starts a scroll in the first 100 ms. Mode 2 applies the same movement threshold without this wait.
- R11 booted in mode 2. The operator confirmed immediate fast dragging and two-finger scrolling on the desktop. The GPU rotation job started automatically and completed 1320 transfers without reported failure or abandonment.
- R19 used Pen \(13,2\) with separate mouse and keyboard reports. R21 entry 4 paired a Touch Screen \(13,4\) with IOMFBUUID. AppleUserHIDEventService reported a 190 x 118 mm surface. WindowServer recorded five paths, 154 downs and 154 ups. The operator confirmed pinch zoom and three-finger Mission Control.

### Completion criteria {#input-completion}

- All three buttons produce the expected HID/PMU events and touches map to the 1904x3040 panel with stable contact IDs.

### Current limits {#input-limits}

- The controller and report support ten contacts. Five simultaneous contacts were measured on R21. Pen and iPadOS behavior remain unverified.

### Next action {#input-next_action}

- Check long drag distance at 2x scaling, release on sleep, three-finger down and horizontal swipes for Spaces. Verify pen geometry separately.

### Evidence {#input-evidence}

- `source`: [Configures SPI19 and starts touch and button processing.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurTouch/BaldurTouch.cpp)
- `source`: [Publishes board input to HID.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurTouch/BaldurHidInput.cpp)
- `source`: [Encodes ten contact slots, contact count and scan time in a 64-byte report.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurTouch/BaldurNt36536.c)
- `source`: [SPI19 startup stops before SE access if any requested clock is off. Firmware loading has a separate progress message.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurTouch/BaldurTouch.cpp)

## GPU {#gpu}

`implemented`

Components: `ArmSmmu4K`, `AdrenoPM4`, `AdrenoMetal`, `Adreno740`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- SM8850P with Adreno 840v2 \(gen80200\). The four board-specific GMU, SQE, AQE and ZAP firmware inputs are identified by SHA-256 in proprietary-files.txt.

### Configuration {#gpu-configuration}

- AdrenoMetal pulls in Adreno740, AdrenoFirmware and Sm8550Platform as catalog dependencies. The board maps the embedded Adreno740 archive to build-baldur-a840.py for SM8850P hardware.
- Both profiles map the Adreno740 archive requirement to build-baldur-a840.py. The macOS 27.3 \(26C5035r\) runtime selects m2v with gpu\_addon=true. The default iPadOS profile keeps gpu\_addon and appsync disabled.

### Procedure {#gpu-procedure}

- Match local gen80200 files against the TB323FU hashes. Stage the Turnip inputs in the framework checkout, then check the GPU archive, firmware load, submission and fence results.

### Development findings {#gpu-findings}

- R177p \(records/2026-12-28-r177p.md\) 五路 AHB 均回读 0x1b11，CX 初值 724567694，73 个样本均一致。GMU 减 CPU 首读中位数 74 个计数。2208 个恢复表值零差异，四次停流和八轮 Metal 通过。仍保留 PERF\_SET，未验证 GX 断电。
- R177o1 \(records/2026-12-28-r177o1.md\) 保持 R177n 的初始化和持电策略。2208 个恢复表值零差异，四次停流正常，八轮 Metal 共享读写正确。CX\_MISC 73 次读零，GX 断电未测。
- R177n \(records/2026-12-28-r177n.md\) SP 与两条管线 RB 的 12 次回读符合初始化值。恢复表 2208 个值零差异，四次 GX 停流正常。混合负载八轮 Metal 共享读写零差异。未撤最后一路持电请求。
- R177m \(records/2026-12-28-r177m.md\) 首读表头 00413047、protect63=80027c06。休眠前后 12 次分区核对共 2208 个值无差异，四次 GX 停流应答正确。末路持电未撤，未验证断电恢复。
- R177l \(records/2026-12-28-r177l.md\) 保留 GPU PERF\_SET 和共享内存带宽请求。8 次并发 Metal 每次核对 20611584 像素零差异，GX 实际断电未证实。
- R177k \(records/2026-12-28-r177k.md\) 常驻 PERF\_SET 保持。并发 8 次 Metal 每次 20611584 像素零差异。GX 断电未验证。
- R177j \(records/2026-12-28-r177j.md\) 板级休眠时仅释放负载请求，常驻 PERF 保持。并发 8 次 Metal 每次 20611584 像素零差异。GX 断电未验证。
- R177i \(records/2026-12-28-r177i.md\) 内屏零散更新保留 32 ms 唤醒加速，连续更新和触控仍走原响应。亮屏锁屏平均 GPU 请求从 1000.08 降到 725.28 MHz。启动后一次等待 56.415 ms，八轮 Metal 复测未复现，像素零差异。GX 仍持电。
- R177h2 \(records/2026-12-28-r177h2.md\) 三轮并发的 24 次 Metal 共享像素检查零差异。首轮 55 份 GMU 功能字均为 04500200。GX 断电待验证。
- R177g \(records/2026-12-28-r177g.md\) 混合负载下 55 份 GMU 采样均保留 04500200。桌面持有 PERF\_SET，完整 GX 断电待验证。
- R177f \(records/2026-12-28-r177f.md\) GMU 功能位在混合负载 55 次和四轮唤醒后均为 04500200。桌面保持 PERF\_SET，模式 3 临时使用 GPU\_SET，GX 断电未证实。
- R177e \(records/2026-12-28-r177e.md\) 64 次 VRB 和 TCS1 观测通过，Metal 共享读写未见差异。日常持有 PERF\_SET，模式 3 临时取得 GPU\_SET。
- R177d \(records/2026-12-28-r177d.md\) 64 次 VRB 和 TCS1 诊断、10 轮 Metal 共享读写通过，保留 GPU\_SET。
- R177b \(records/2026-12-28-r177b.md\) 112 次 VRB 及 TCS1 核对与 10 轮 Metal 共享回读通过，仍保留 GPU\_SET。
- R177a \(records/2026-12-28-r177a.md\) 息屏 BW0 和 BW1 各 24 次分别对应 DDR\[9\]=0 和 0x2000064c。112 次 VRB 和 TCS1 检查与 10 轮 Metal 共享回读通过。
- R177 \(records/2026-12-28-r177.md\) 64 次 VRB、TCS1 读取正常，10 轮 Metal 共享回读零差异。保留 GPU\_SET。
- R176z \(records/2026-12-28-r176z.md\) 两档和 SS3 前后 140 次读取均确认固件回写。27 轮 Metal 共享读写均通过。完整 GX 断电待验证。
- R176y \(records/2026-12-28-r176y.md\) 两档各 128 次 HFI 和 PERF。475 MHz 的组中位数分别快 13/16 和 15/16 对，Metal 耗时 P50 只快 7/16 对。总计 50 轮共享读写零差异。未验证完整 GX 断电。
- R176x \(records/2026-12-28-r176x.md\) GMU 首次实测 200007 → 475009 → 200004 kHz，32 次短时切换均恢复原配置。全程保留电源请求，未测完整 GX 断电。10 轮 Metal 共享读写零差异。
- R176w1 \(records/2026-12-28-r176w1.md\) 保持 GPU\_SET，55 次 TCS1 读数与请求相符。四次 GX 停流握手通过，Metal 十轮共享读写零差异。
- R176v2 \(records/2026-12-28-r176v2.md\) 保持 GPU\_SET。恢复表 2904 项、四次 GX 停流握手和 55 次 TCS1 档位取样通过。Metal 十轮共享读写零差异。尚未验证完整 GX 断电。
- R176u1 \(records/2026-12-28-r176u1.md\) HFI 档位和带宽表分别为 74 与 160 字，应答、排空与命令回读均通过。85 次 TCS1 GX 档位编码均匹配，恢复表 2904 项一致。尚未验证 GX 断电。
- R176t \(records/2026-12-27-r176t.md\) A840 持电核对恢复表 2904 项、GX 停止握手 4 次。混合负载 8 轮 Metal 共享读写无差异，未验 GX 完整断电。
- R176r \(records/2026-12-27-r176r.md\) A840 恢复值 2904 项、停流 4 次、两轮系统 Metal 及共享读写通过，保持供电。
- R176q1 \(records/2026-12-27-r176q1.md\) 2904 项恢复值和两轮系统 Metal 共享读写未见差异，停流确认 4/4。未测 GX 完整断电。
- R176p1 \(records/2026-12-27-r176p1.md\) 保留 GPU\_SET，2904 项恢复值及两轮 Metal 共享读写一致，停流确认 4/4。GX 完整断电待验。
- R176o \(records/2026-12-27-r176o.md\) 22 份快照的 AO 模式、延迟及滞回均为 02220000/00110111/00055555。2904 项恢复值和 14 轮 Metal 共享读写一致。9008、90bc、8060 使能仍为 0。
- R176n \(records/2026-12-27-r176n.md\) 两次启动均为 cc\_vote=3e/be/be、cc\_off=80/00/00。CXO\_AON 与 AHB 使能读回为 0，GX 断电仍待验。2904 项恢复值、四次停流和三轮系统 Metal 通过。
- R176m \(records/2026-12-27-r176m.md\) SS3 后系统 Metal 基础及共享读写无差异。
- R176k1 \(records/2026-12-27-r176k1.md\) 三个分区、每次 242 项，SS3 前后各两轮共 2904 个值无差异，GX 停流四次通过。三轮系统 Metal 读回正确，未受控完成 GX 断电。
- R176j \(records/2026-12-27-r176j.md\) 休眠前后系统 Metal 基础和共享读写各通过两轮，零差异。保留 PERF 请求。
- R176i \(records/2026-12-27-r176i.md\) RPMh 启动序列 f/f/f/0，GBIF 0/8/8，十路 TCS 就绪。8 次局部 GX 握手和 GPU\_SET 对照通过。SS3 前后两轮系统 Metal 零差异。未测完整断电。
- R176h \(records/2026-12-27-r176h.md\) SS3 后四次持电 GX 停流握手通过，系统 Metal 两轮零差异。未释放 PERF。
- R176g \(records/2026-12-27-r176g.md\) 内屏空闲且所有命令已退休才撤销带宽。十轮息屏为零，唤醒回到档 11。息屏三轮和恢复后一轮共享缓冲 Metal 零差异。GX 仍持电。
- R176f \(records/2026-12-27-r176f.md\) 六份快照确认 GMU 保存表首项终止，独立项偏移 0x821，子域 GDSCR 为 0xf8223800。持电停流 8 次和系统 Metal 两轮均通过。
- R176e \(records/2026-12-27-r176e.md\) A840 持电测试 RBBM\_GBIF\_HALT\_ACK。SS3 前后 12 次均为 0→1→0，未出现异常中断，Metal 两轮无错。GX 断电待验。
- R176c1 \(records/2026-12-27-r176c1.md\) 按 Gen8 HOST 接口写主机和切片的刷新命令，首次从 0 到 1。保留 PERF，不触碰 GMU 专用寄存器。GX 断电重启的原因仍待定位。
- R176b \(records/2026-12-27-r176b.md\) GMU 0x50030021 实测 hyst=1680，隔离与刷新条件均成立，保存列表字段非零。持有 GPU\_SET 的两次控制测试无错误，GX 断电仍待解决。
- R176a1 \(records/2026-12-27-r176a1.md\) A840Core 中只更新相机 sysctl 说明。GPU 保持供电，SS3 后复测系统 Metal 和共享读写。
- R175y \(records/2026-12-27-r175y.md\) Enlarged the existing camera sysctl status buffer in A840. No GPU policy changes. Metal shared-rw verified 2064384 words and 20611584 pixels after SS3 without mismatches.
- R175w \(records/2026-12-27-r175w.md\) Updated the existing camera sysctl help in A840 for receiver clocks and CSID reset. No changes to the GPU power policy. Metal shared-rw checked 2064384 words and 20611584 pixels without mismatches after sleep.
- R175v \(records/2026-12-27-r175v.md\) The A840 sysctl registry now describes the third GC08A8 probe mode. GPU power and IRQ settings were unchanged. After the camera and SS3 trials, Metal shared-rw verified 2064384 words and 20611584 pixels with zero mismatches.
- R175u \(records/2026-12-27-r175u.md\) Checked the GMU 0x50030021 idle predicates with GPU\_SET held before and after SS3. Both checks reported blocked=000 and tag=a8403007. No release trial. GX collapse remains unverified. Metal readbacks had zero mismatches for 256 words, shared 2064384 words and 20611584 pixels.
- R175t \(records/2026-12-27-r175t.md\) Adjusted dependent ARC votes and set the GX waits after GPU\_SET. Readback f8223800 to f822f800 with arc\_adj=0/0. Only the polling trial acknowledges a lone retired timestamp. GPU\_SET controls passed in both modes. R175t4 kept IFPC pinned and passed system Metal before and after timed sleep with zero data or pixel mismatches.
- R175s \(records/2026-12-27-r175s.md\) With the display off, GPU\_SET held and SPI 332 idle and masked, the control returned a8403007 with pwr=0 ao=0. Releasing the hold on R175s reset the device. The IRQ desktop now rejects that one-shot release. Leave IFPC pinned pending a confirmed GX restore.
- R175f \(records/2026-12-27-r175f.md\) Applied a thermally bounded 1600 ms UI floor on wake.
- R173 expands Adreno 840 GMU IFPC infrastructure in BaldurA840Ifpc.h and BaldurA840Core.c to the full 2,392 B \(84/48/110\) pwrup\_reglist in a dedicated 8 KiB BO, adds SM8850P GX GDSC + RBBM HWCG registers, XOCLK\_4 IFPC residency counters, and non-legacy OOB\_PERFCOUNTER\_SET support \(verified by check-baldur-r151.py 10/10 ASan/UBSan and deployed live on TB323FU R173k with GX still safely pinned ON by default pending USB CDC capture in R174\). See records/2026-12-27-r173.md.
- R172b / R172c adds Adreno 840 GMU IFPC Phase 1 infrastructure \(BaldurA840Ifpc.h, BaldurA840.h, BaldurA840Core.c: 1852 B 84/48/65 pwrup\_reglist + D-cache clean, HFI FEATURE\_CTRL\(IFPC=9, 1, 0x1680\), CX GMU\_ALWAYS\_ON\_COUNTER lock-free timestamp, DRAM shadow RPTR, OOB LOAD/USER holds, hw.baldur\_gpu\_ifpc / hw.baldur\_gpu\_ifpc\_stats\). Live TB323FU verified boot-time IFPC arming cleanly \(boot=1 pwrup=1, HFI ACKed, ka=11980+, issued==retired, fail=0, irq\_to=0\) while safely pinning GX ON via GPU\_OOB\_HOLD\_USER \(hw.baldur\_gpu\_ifpc=0 default\); dynamically enabling hw.baldur\_gpu\_ifpc=1 and releasing LOAD during screen-off triggers an XNU kernel panic \(tested with both bw0=1 and bw0=0, clean auto-reboot back to R172c\), queued for USB CDC panic PC/ESR capture and fix in R173. See records/2026-12-27-r172.md.
- R167 splits BaldurA840Core.c drag telemetry into class=2 \(single WindowServer job ahead\) vs class=3 \(multi-job WindowServer ahead\) and conducts live fullscreen Weather.app A/B on TB323FU: stock 41.79 FPS / gpu\_busy=86.4% / wait\_max=30.51 ms, global /tmp/nm\_disable\_gmem regressed to 30.25 FPS \(2.5x worse wait\_us\), whereas MEMLAT floor=1 \(DDR 5333 / LLCC 1350\) + NATIVE\_METAL\_SCHEDULED\_PRESENT=1 cut gpu\_busy to 70.3% and wait\_us by -25.7%; selective NativeMetal V2 FB-&gt;SYSMEM + GMEM partition preservation queued for R168. See records/2026-12-26-r167.md.
- R166 adds hw.baldur\_drag \(0..3\) and baldur\_a840\_drag\_sample\(\) in BaldurA840Core.c \(plus hw.baldur\_touch\_status/sense sysctls and BALDUR\_ROTATE\_TRACE=stages in scripts/baldur-gpu-rotate.mm, compiled zero-warning -Wall -Wextra -Werror\) to split GPU rotation queue latency into pre/ahead/own/post\_us with opt-in AC high-Hz touch peak mode. Live TB323FU verified hw.baldur\_drag=1 telemetry \(class=0 n=590 bw11=590/590 lt826=0/0 pre/ahead/own/post\_us=820/0/837/47\) and hw.baldur\_gpu\_irq mode=2 4110/4110 fallbacks=0. See records/2026-12-26-r166.md.
- R165 adds GPU\_KICK\_DISPLAY / baldur\_a840\_kick\_display\(\), AC/bypass awake interactive frequency floor \(578/646 MHz while Battery keeps 222 MHz idle + instant boost\), quiet-mode tick\_ms preservation, and hw.baldur\_dpu\_timing/dfps\_status/refresh\_hz sysctls in BaldurA840Core.c, plus expands baldur-gpu-rotate.mm source cache 4 -&gt; 6 slots \(host compile verified\). Live TB323FU verified 222 MHz idle residency dropped from 55% to 9 ms awake, cutting rotate max latency from 11.6 ms to 1.15 ms \(-90.1%\) at locked 165.01 FPS with gpu\_src=gpuss, vote\_errors=0, and hw.baldur\_gpu\_irq mode=2 15444/15444 fallbacks=0. See records/2026-12-26-r165.md.
- R164 enables Adreno 840 18 MiB GMEM system-wide via patches/native-metal/baldur-a840-gmem-18mib.patch in scripts/build-baldur-native-metal.py \(BaldurNativeMetal.bundle SHA 11502e95, CDHash 1a82ed28, kill-switch BALDUR\_A840\_DISABLE\_GMEM\). Live TB323FU baldur-native-probe ABBA passed all 12 modes with 0 pixel mismatches: rt-panel 3040x1904 Private UBWC6 + GMEM 1.47x host / 1.52x GPU, 1080p 1.46x / 1.55x, 4K 1.54x / 1.59x, textures12-100 1.94x GPU; live desktop baldur-metal-check-r163 verified all formats bad=0, verify-pacing 4016.38 / 4000.49 FPS \(p50=0.244 ms\), bench-compositor 580.08 FPS \(p50=1.703 ms, miss\_8.33ms=0\), and bench-alu 1290.67 FP32 / 1262.38 FP16 GFLOPS / 56.99 GB/s. See records/2026-12-26-r164.md.
- R163 enables independent GPUSS TSENS5 mode=2 by default with 3-scan qualification \(rollback tb-gpu-tsens=0\), fixes CPU-proxy raw-spike bypass + IIR rounding, raises GPU thermal ceiling to 55..120 C \(default 110/115/120 C\), adds 3rd-fence GPU\_KICK\_BACKLOG + pending-head telemetry, and tightens Battery idle UI responsiveness in BaldurA840Core.c. Live TB323FU verified gpuss valid=2047 staying 80.2-85.7 C \(gpu\_src=gpuss, gpu\_tier=0, gpu\_cap\_mhz=1200\) even while CPU reached 104.3 C under sustained CoreMark 8T, sustaining 1699.87-1704.27 FP32 GFLOPS / 61.53-62.99 GB/s / 585.42-594.45 4K compositor gpu\_fps \(verify all bad=0, verify-pacing 4091.37 fps, issued=38554 == retired=38554, vote\_errors=0, gpu\_irq mode=2 6970/6970 empty=0 fallbacks=0\). See records/2026-12-26-r163.md.
- R160 promotes NativeMetal V2 \(UBWC 6.0 / HBB=16 private targets + direct-IOSurface fast invalidation + FastSync + method-11 shared state page\) and adaptive GPU completion IRQ \(hw.baldur\_gpu\_irq\_mode=2, hw.baldur\_gpu\_interactive=1\) to default desktop. Live TB323FU check151 verify passed all formats bad=0 with 3996.14-4175.79 gpu\_fps verify-pacing \(p50=0.250 ms, miss=0\); check151 bench achieved 592.55-599.92 4K compositor gpu\_fps \(3.25-3.29x vs R154 182.14, FastSync ccu\_saved=1999/2000\), 56.37-63.06 GB/s bandwidth, and cold-peak 1705.20 FP32 / 1690.83 FP16 GFLOPS \(1178.19/838.33 post-load\); hw.baldur\_gpu\_irq reported 7341/7341 fences, 0 empty/fallbacks \(16.8 us idle / 34.5 us load\). See records/2026-12-26-r160.md.
- R159 adds patches/native-metal/baldur-a840-private-ubwc6.patch and baldur-direct-ios-fast-inv.patch in scripts/build-baldur-native-metal.py, laying the foundation for the R160 3.29x NativeMetal V2 4K compositor speedup. See records/2026-12-26-r159.md.
- R158 cures the R156 asleep warm-reset by adding baldur\_a840\_display\_power\_notify\(\), asleep 578 MHz/BW3 non-clamshell cap \(baldur-a840-screenoff-max=10, 100 ms hysteresis\), and asleep active-GPU TSENS5 GPUSS override \(baldur-gpu-asleep-tsens=1, 11/11 channels even in mode=0\), plus fixing DDR decoupling \(&lt;920\) and adding hw.baldur\_cam\_phase0 / hw.baldur\_video\_status / hw.baldur\_video\_probe sysctls. Live TB323FU verified 3x back-to-back asleep check151 bench with 0 warm resets \(554.6-556.4 FP32 GFLOPS / 15.2 GB/s, live TSENS5 47.1-47.9 C valid=2047\) and instant awake recovery to new all-time highs 1290.34 FP32 GFLOPS / 52.01 GB/s / 735.22-745.20 4K compositor gpu\_fps. See records/2026-12-25-r158.md.
- R156 updates BaldurA840Core.c and BaldurA840Uc.cpp for VM16K \(separating 4 KiB GPU SMMU pages from 16 KiB XNU logical pages in pool/paged-BO/pmap calls\) with zero changes to both userspace GPU drivers; live TB323FU verified both R150 full150 NativeMetal V2 and m2v under hw.pagesize=16384, passing check151 verify \(all bad=0\), r154\_va39\_stress 2.00 GiB \(0 mismatches/faults/leaks\), and check151 bench \(1258.44 FP32 GFLOPS, 47.77 GB/s, 727.96 4K compositor gpu\_fps, dp\_under=0\). Notes one asleep warm reset during check151 bench on boot 2. See records/2026-12-25-r156.md.
- R155 exposes runtime RW hw.baldur\_dpu\_ext\_smmu \(0/1/2, default 0\) and RO hw.baldur\_dpu\_ext\_smmu\_stats in BaldurA840Core.c to control and observe live DPU13 SID 0x0800 SMMU takeover and external 4K120 zero-copy scanout alongside R150 full150 NativeMetal V2. See records/2026-12-25-r155.md.
- R154 upgrades GPU SMMU to 39-bit VA \(512 GiB total, 16 GiB for clients 0..3, 8 GiB for app clients 4..47; rollback baldur-gpu-va39=0\), raises BALDUR\_GPU\_MAX\_BOS to 16384, adds physicalMask=0 paged BO retry, raises GPU/DDR thermal tiers to 95/98/101 C and 95/92 C with CPU-proxy Tier-1 smoothing, and updates dual BaldurNativeMetal.bundle to R150 full150 \(43d29f51\). Live Y700 stress passed 2.00-3.00 GiB live IOSurface MTLTextures \(GPU clear + 32 MiB blit readback, 0 mismatches, 0 faults, 0 leaks\) on both compat and NativeMetal V2; &lt;95 C check151 bench hit 1507.51 FP32 GFLOPS / 51.68 GB/s on NativeMetal V2 \(1267.29 / 49.90 on m2v\) and live dual-4K120 Bilibili ran at WindowServer 17.3% / WebKit.GPU 2.2% CPU with 0 errors. See records/2026-12-25-r154.md.
- R153 raises BALDUR\_GPU\_MAX\_BOS/TOKENS to 8192, adds kernel-owned non-contiguous paged BO fallback with race-free map\_pins WC mapping \(rollback baldur-a840-paged-bo=0\) and paged IB0 inspection, and enables joint hw.baldur\_bw\_policy=7 + hw.baldur\_gpu\_therm\_smooth=1 by default \(rollbacks baldur-bw-policy=0, baldur-gpu-smooth=0\). Passed ASan/UBSan + TSan host suites; live Y700 stress verified 880 MiB single-client and 1.7 GiB dual-client compute/WC readback \(0 mismatches\), 1.91 GiB peak soft cap, 0 leaks \(paged\_live=0, tlb\_quarantined=0\), check151 bench 1256.49 FP32 GFLOPS / 49.17 GB/s, and resolved heavy Safari webpage MTLTexture ENOMEM stalls \(WebKit.GPU CPU 82% -&gt; 12-15%\). See records/2026-12-25-r153.md.
- R152 device-verified check151 verify \(all bad=0\) and bench \(1250.48 FP32 GFLOPS, 47.93 GB/s, 724.07 4K compositor gpu\_fps\), and live 8-round dual-4K120 ABBA/BAAB with hw.baldur\_bw\_policy=7 \(TSENS5 ch11 DDR 65.8-67.7 C, over-cap -62.48%, busy -14.82%, vote\_errors=0\). Live Safari+4K120 browsing exposed fixed 1024 MiB contiguous GPU pool exhaustion and fragmentation \(bo\_alloc ENOMEM free=19/1024 MiB max=8 MiB, tables=1756/2048\), queued for R153. See records/2026-12-25-r152.md.
- R150 standalone device-verified on Y700 Adreno 840v2 \(R145 kernel, 60-process ABBA+BAAB, 0 pixel mismatches, 7471 submits issued==retired, dp\_under +0, desktop unchanged\): shared-rw -19.62% \(748.33 -&gt; 0 MiB clean\), layers -2.29%, rt-private -1.50% \(workerToSchedule -38.1%\), nocopy-rw 30.00 MiB post-fence direct IOSurface dc civac \(60/60\), rotate-ab depth=3 -1.5% \(48.74 GB/s\); textures12 \(+1.11%\) and buffers \(+3.44%\) regressed slightly; both rollback env vars live-verified. See records/2026-12-25-r150.md.
- R151 hardens BaldurA840 client teardown \(per-connection closing barrier and dropAllViews\), tracks SMMU TLB unmap failures via gpu\_stat\_tlb\_quarantined \(preserving CB\_TLBIASID + TLBSYNC\), adds HFI sleep RX drain/rearm, DCVS backoff/fuse and screen-off OPP1 clamp, non-blocking fault recovery, default-off hw.baldur\_gpu\_therm\_smooth and hw.baldur\_bw\_policy \(TSENS5 ch11 DDR\), and baldur-metal-check verify/bench modes. Deployed and verified on Y700. See records/2026-12-25-r151.md.
- R149 observed two unexpected boot transitions on R145. Both display processes now use the compatibility driver. Eight trials showed no gain from panel IRQ waits. The independent control tool now targets the built-in screen. See records/2026-12-25-r149.md.
- R148 requires a preceding matched marker for complete DP timing batches. In eight dual 120 moves/s trials on R145, serial and shared maintenance plus copy measured 85.21 and 85.09 external confirmations/s. No new underruns. Serial remains the default. See records/2026-12-25-r148.md.
- R147 groups external confirmation gaps by preceding GPU policy and primary retirement observations. The standalone probe ran on R145. Twelve 4K120 tests recorded 6485 flips without new underruns. Long gaps occurred both within and above the GPU cap. See records/2026-12-25-r147.md.
- R146 validates active gap totals, missing values and complete batch coverage for R145 delivery markers. Tested on R140 logs, synthetic rows and 3598 active gaps from 30 complete R145 batches. See records/2026-12-25-r146.md.
- R145 splits the external copy-to-validation gap at parent completion. Both sanitizer passes covered 14 groups. Kernel built and signed image checked across six builds. Verified boot\_b readback, NativeMetal and dual displays. Eight 4K120 trials recorded 4643 external flips with zero underruns. At 60 internal and 120 external move requests per second, the mean time from callback return to validation was 5.53 ms. See records/2026-12-25-r145.md.
- R144 aligns external cadence, copy and release markers by timestamp. Fourteen markers on one continuous R140 stream put the two desktop log entries 33 to 57 microseconds apart. No change to scanout. See records/2026-12-25-r144.md.
- R143 correlates slow AppKit dispatches with 4K120 confirmation gaps on R140. Only 2 of 77 gaps spanning at least 2.5 refresh periods overlapped a recorded slow WindowMoved event. The cause of the remaining delays is open. See records/2026-12-25-r143.md.
- R142 bounds external flip confirmation intervals on R140. At 4K120, 379 of 1034 intervals reached 12.5 ms with two moving windows and 232 of 1193 with one. No new underruns. This measures driver confirmation, not visible pixels. See records/2026-12-25-r142.md.
- R141 pairs the slowest event per move with thread CPU time and brackets external latch counts. Tested on R140 with 227 paired samples in four of eight control runs. The startup stall remains open. See records/2026-12-25-r141.md.
- R140 adds optional joined copy helpers after full cache maintenance. Both sanitizer runs passed 13 groups. Verified boot\_b readback and native desktop. Sixteen dual-screen WebKit runs recorded 8120 latches at 4K120 without underruns. The copy helper showed inconsistent gains across test orders. Restored both defaults. See records/2026-12-25-r140.md.
- R139 host tests verify texture purge, invalidation and restore on A840 and A740 against RAM and VA limits. 36 cases and 13 related checks passed across three builds. No tablet change. See records/2026-12-25-r139.md.
- R138 keeps the current external fence deadline on early wakeups and includes the SoCCP retry. Twelve replay groups and 1024 blocks across four images passed. Verified boot\_b and both native display clients. 4K120 extended mode with no underruns in 28 motion runs. Cross-display activity depends on desktop coverage and window position. Early rechecks averaged 87.17 vs 86.35 latches per second. See records/2026-12-25-r138.md.
- R137 adds optional descriptor shape reuse for direct pinned buffer views. All 6048 device frames matched. Median paired total time fell by 6.72 and 7.34 percent in the view workload. No desktop claim. See records/2026-12-25-r137.md.
- R136 compares an opt-in immutable descriptor snapshot in isolated A840 apps. All 6048 rendered frames matched. Paced buffer views encoded 2.71 percent faster but ordinary textures regressed by 1.61 percent. Not enabled by default. See records/2026-12-25-r136.md.
- R135 adds per-row streaming with optional DSI, GPU queue, IRQ and clock correlation. The R133 compatibility session delivered 7249 records in 145 s. WebKit motion averaged 112.08 external latches per second alone and 91.18 with simultaneous panel motion. See records/2026-12-25-r135.md.
- R134 adds bounded-rate notifications for an unread SoCCP OPEN. Deployed in R138. Normal channel open, retry only verified by replay. The second unexpected restart on R133 returned both display processes to the compatibility driver with 4K120 available. See records/2026-12-25-r134.md.
- R133 booted on the tablet with 4K120. The optional early fence retry did not consistently improve throughput. Internal occlusion changed external cadence. An unexpected new boot left SoCCP at wait-open. See records/2026-12-25-r133.md.
- R132 measured 110.92 versus 97.80 external latches per second for matched local WebKit windows without and with a moving panel window. Parallel cache maintenance gave no consistent throughput gain. See records/2026-12-25-r132.md.
- R131 measured 80.99 external latches per second over 50 samples during manual Safari dragging at 4K120. No underruns. Independent motion requests now report oversubscription. See records/2026-12-25-r131.md.
- R130 records verified R126 boot readback, successful restart, native plugin in seven processes and eight built-in window runs. Standalone shared views took 37 percent less time at P50. No general desktop gain claimed. See records/2026-12-25-r130.md.
- R129 selects the A840 host transport before device creation. Both simulated layers agree, 16 frame payloads match between R120 and R121. This corrects the earlier host configuration only. See records/2026-12-25-r129.md.
- R128 drains delayed Metal callbacks after the measured interval and checks every layer and phase. Signed standalone tool passed host concurrency and timeout tests. Device comparison pending. See records/2026-12-25-r128.md.
- R127 tags internal VBlank samples by power cycle and uninterrupted IRQ coverage. A 100000-iteration host replay preserved callbacks and an injected 50 ms gap. No device update. See records/2026-12-25-r127.md.
- R126 integrates the R125 kernel and the unchanged R121 plugin. All 1536 blocks across six local images passed verification. Device tests pending. See records/2026-12-25-r126.md.
- R125 rechecks stream transitions and separates DisplayPort frame submissions by attachment. Coalesced events, unplug during copy and fallback polling passed offline replay. Device validation pending. See records/2026-12-25-r125.md.
- R124 handles gated external swap queue cancellation before the parent releases pending requests. Same-address reuse simulation passed. The kernel has not been deployed. See records/2026-12-25-r124.md.
- R123 pairs the R122 kernel with the R121 native plugin. Offline checks covered all 1280 blocks across five signed image generations. No deployment. See records/2026-12-25-r123.md.
- R122 aligns CPU readback windows with actual callback timestamps and compares both clusters against the previous accepted request. Simulated decisions matched over 200000 callbacks. Device results pending. See records/2026-12-25-r122.md.
- R121 Optional direct access index for large batches on R120. Host A840 encoder improved on an imported buffer with 192 views and remained similar on owned textures. Eight PM4 frames matched. No device performance claim. See records/2026-12-25-r121.md.
- R120 Optional block-region blits on R119 avoid copying a complete mip chain for a single linear compressed texture level. Built, host command and M4 data checks passed. Y700 validation pending. See records/2026-12-25-r120.md.
- R119 Optional no-copy texture usage fix on R108 keeps direct writable spans writable and preserves read-only imports. Compiled, host tests passed for both policies, no device deployment. See records/2026-12-25-r119.md.
- R118 rearms panel pacing after a display power cycle and excludes stale scan counters. Kernel built, host replay passed, not included in R116. See records/2026-12-25-r118.md.
- R117 adds byte-checked BC7 transfers to the standalone probe. Host system Metal passed aligned cases. Native mock packets were inspected, A840 data pending. See records/2026-12-25-r117.md.
- R116 combines the R114 kernel and unchanged R108 native plugin. All 1024 blocks across four local images were checked. The tablet has not booted this candidate. See records/2026-12-25-r116.md.
- R115 adds a device-only Metal diagnostic and separate startup markers. Host discovery, fault simulation and rotation checks passed, device tests pending. See records/2026-12-25-r115.md.
- R114 keeps prior plans and retries RGB8 transfer unit calculation at higher link capacity, retries extended capability reads and accounts for slow final frames. Host checks only. See records/2026-12-25-r114.md.
- R113 restores a timed-out external mode once and rejects stale requests across HPD or a later change. Kernel built and 24 host cases passed, tablet pending. See records/2026-12-25-r113.md.
- R112 bounds delayed split desktop handoff by the active timing and confirms scan position before switching. Host replay passed. Kernel built, untested on device. See records/2026-12-25-r112.md.
- R111 keeps the exact active timing during nominal mode deduplication, requests fresh PHY initialization on lane changes and checks TPS4. Kernel built, host replay only. See records/2026-12-25-r111.md.
- R110 adds optional active-console checks and time-limited idle sleep assertions for remote tests. Verified on the build host only. See records/2026-12-25-r110.md.
- R109 combines the R105 kernel and R108 native plugin. All 768 compressed blocks across three local packages verified. No device update. See records/2026-12-25-r109.md.
- R108 preserves specialization fields and published binning variants on compiled function copies. Host clone checks passed with and without AIR. Device testing is pending. See records/2026-12-25-r108.md.
- R107 adds opt-in private BGRA8 tiling and layout-checked two-pass readback. Host tests only. Three runtime failures also reproduce on R102. See records/2026-12-25-r107.md.
- R106 traces rotation teardown and interrupted startup windows. Apple GPU and synthetic presenter checks only. See records/2026-12-25-r106.md.
- R105 adds a bounded dual DSI address observation window on the original panel route. Host replay only, no primary flips. See records/2026-12-25-r105.md.
- R104 adds an optional recheck between the wake floor and resume thresholds. Kernel built, default off, simulation only. See records/2026-12-25-r104.md.
- R103 adds window-aligned cluster readback, GPU vote distribution and DDR request intervals to the motion probe. Host replay only. See records/2026-12-25-r103.md.
- R102 adds optional single-viewport clipping with 720 host comparisons. Compiled only, disabled by default. See records/2026-12-25-r102.md.
- R101 adds optional CPU-side packet counts for WindowServer and matches capture waits by fence. Host tests passed. Not deployed. See records/2026-12-25-r101.md.
- R100 adds optional PM4 packet indexing. Host differential and sanitizer tests passed. Tablet results pending. See records/2026-12-25-r100.md.
- R99 binds external retries to their source. Host replay and a signed candidate with R98 passed offline checks. Not deployed. See records/2026-12-25-r99.md.
- R98 adds optional lazy A840 relocation indexing. 240 host cases matched byte for byte. No tablet rollout. See records/2026-12-25-r98.md.
- R97 Optional ext-flush 2 cleans pinned external frame runs while retaining virtual fallback. Compiled and replayed, not deployed. See records/2026-12-25-r97.md.
- R96 A840 expands contiguous import segments and takes ownership of the original page array. Kernel compiled, host coverage only. See records/2026-12-25-r96.md.
- R95 CPU thermal release waits one observation on loss of the last hottest sensor and holds on absent data. Kernel compiled, only offline traces replayed. See records/2026-12-25-r95.md.
- R94 adds optional WindowServer CPU timeline alignment with display queue gaps. Tested offline, no new device measurements. See records/2026-12-25-r94.md.
- R93 decouples internal scanout waiting tests from overlay availability. Polling remains the default. Host replay passed, hardware pending. See records/2026-12-25-r93.md.
- R92 separates pre-queue intervals in archived move traces and adds pool measurements to the device tool. New device runs pending. See records/2026-12-25-r92.md.
- R91 adds optional A840 occupancy-aware shader retry selection. Host output and cross-cache checks passed. No device timing yet. See records/2026-12-25-r91.md.
- R90 moves large wired BO clears outside the submission lock, checks client lifetimes and rejects incomplete clears. Host concurrency replay passed. Hardware validation pending. See records/2026-12-25-r90.md.
- R89 keeps cursor-only updates from changing primary blank and wake state. 61,440 combinations replayed offline. Hardware validation pending. See records/2026-12-25-r89.md.
- R88 adds optional A840 AIR hoist pruning. Offline compiler outputs and cache interoperability passed. Tablet validation pending. See records/2026-12-25-r88.md.
- R87 separates six rotation startup intervals and keeps one full worst frame. Historical replay and host pixels passed. Device test pending. See records/2026-12-25-r87.md.
- R86 encodes the internal 120 Hz comparison profile with DisplayID Type VII. Host-only, default scheduling and external EDID unchanged. See records/2026-12-25-r86.md.
- R85 rechecks split DSI counter reads and exposes measured scan rates separately from swaps. Kernel and utility built and replayed on host only. See records/2026-12-25-r85.md.
- R84 adds opt-in test card tracking and Metal startup diagnostics. Only host validation completed. Tablet access stalled during the unchanged baseline test. Last observed GPU queue was empty. See records/2026-12-25-r84.md.
- R83 aligned movement and dispatch intervals with internal display callbacks. All 35 fully covered application gaps of at least 48 ms contained three callbacks. Distinct visible positions remain unverified. See records/2026-12-25-r83.md.
- R82 deployed the R81 native bundle on the R75 kernel. Seven processes mapped it. Safari and Core Image checks passed. Sixteen window trials included 127 application intervals of at least 48 ms. Two planner variants stayed experimental. See records/2026-12-25-r82.md.
- R81 gated hardware pass profiling on A840 after a sampled submission stalled the shared queue. An ordinary restart recovered the R77 desktop. The R81 bundle passed isolated regression tests. CPU clean range counters and 45 trials did not justify changing chunk sizes. See records/2026-12-25-r81.md.
- R80 measured 2810 internal swaps across eight short traces. Mean retirement-to-next-submit was 11.83 ms in Settings versus 4.46 ms in Finder with screen sharing. The old-layer tail was under 0.84 ms on average in both. No display path change. A subsequent hardware pass profiler test stalled the GPU. See records/2026-12-25-r80.md.
- R79 added opt-in command buffer retention caching and deployed a buffer binding probe. In 48 isolated runs, median per-run P50 improved 7.54% on twelve textures and 2.31% on two textures. Two lighter scenes showed slightly higher P99. The desktop remains on R77. See records/2026-12-25-r79.md.
- R78 kept the R77 NativeMetal session and deployed a user-space window probe. Across 7612 rotation handoff intervals, all 60 long app intervals in two Settings tests still contained multiple handoffs. WindowMoved dispatch and shared-surface compositing are under investigation. IRQ wakeups did not consistently improve the measured desktop workload. Default polling restored. See records/2026-12-25-r78.md.
- R77 booted on TB323FU with the R75 kernel. Verified the new NativeMetal plugin in WindowServer and the rotation service. Median wall time fell 11.37% and 6.26% versus R69 in two isolated rendering tests. Under screen sharing, moving a window over active Settings still showed long intervals and only 49.82 to 54.66 internal swaps/s in the two unmasked controls. A separate R76 reboot remains unexplained. See records/2026-12-25-r77.md.
- R76 on R75 with the R69 NativeMetal session. Optional private texture-key and resource planner caches reduced median offscreen wall time by 9.62% in a twelve-texture scene and 5.00% with two textures over 32 interleaved trials against the installed R69 plugin. No desktop speedup claimed. Shared-screen window moves varied with visible content. A subsequent pass-count experiment coincided with an unexplained reboot. Restored R69 and retained the R75 image. See records/2026-12-25-r76.md.
- R75 booted on TB323FU with the R69 NativeMetal session and R72 rotation. Added opt-in Adreno 840 fence interrupts on INTID 332 and HUD counters. Polling remains the default. Shared desktop motion averaged 49.94 vs 50.39 internal swaps/s. Visible background composition is still expensive. See records/2026-12-25-r75.md.
- R74 installed the window workload tool on R71 with R69 NativeMetal and R72 rotation. Visible desktop vs opaque background averaged 102.86 vs 119.75 internal swaps/s. The isolated rotating buffer passed 48 alternating CPU/GPU writer frames. Managed imports are test-only. Cross-process dirty tracking and dual-display performance remain open.
- R72 deployed a user-space adaptive rotation thread policy for Adreno 840 NativeMetal V2 and 120-request host latency telemetry. Four 36-second window tests averaged 90.33 and 92.61 panel swaps/s with inherited and adaptive QoS. Retained the R71 kernel and R69 system plugin. See records/2026-12-25-r72.md.
- R71b user-space trials under launchd. Four 36-second tests averaged 93.39 internal swaps/s with inherited QoS and 96.54 with interactive QoS. Added 600-interval summary and selectable window benchmark duration. Boot image and installed policy unchanged. See records/2026-12-24-r71.md.
- R71 internal display timing on the R69 NativeMetal plugin. Four 600-swap windows show 1.66-1.68 ms to the queue head and about 0.72 ms in parent completion. A temporary interactive rotation thread reached 101.67-101.84 vs 96.00-96.25 swaps/s with tracing off. Default policy unchanged. See records/2026-12-24-r71.md.
- R70 process-only trial on R69. A840 cache maintenance covers the same 64-byte lines in groups of eight. Median per-run offscreen rotation mean fell from 1178.05 to 1065.00 us. No consistent panel swap improvement with System Settings in front. The system driver and boot image remain R69. See records/2026-12-24-r70.md.
- R69 NativeMetal trial. A840 PM4 range lookup matched 270338 reference queries. Both display clients loaded the new plugin. Moving a window over Login Items reached 88.84-89.67 internal swaps/s and 84.50-85.17 with concurrent CPU load. One Safari Canvas readback mismatch remains unexplained. See records/2026-12-24-r69.md.
- R60 one-boot A840 NativeMetal trial. WindowServer and baldur-rotate both loaded BaldurNativeMetal. Rotation sampled 33536 pixels with zero mismatches. The fallback bundle remains installed. A successful command alone does not validate the displayed image.
- R64 accepts the IR3 branchstack limit of 64 on A840 graphics pipelines. Safari recovered on the same page. System indexed and mask checks passed. See records/2026-12-24-r64.md for local CoreMark and Metal workloads, thermal residency and comparison limits.
- R63 checks accumulated indexed draws and instruments PSO rejection. Both WebKit and WindowServer hit the 63 limit with fragment branchstack 64. Use cpu-placement and metrics to compare cluster occupancy.
- R62 refreshes A840 shader immediates on regular draws. Run mask, mask62 and mask-fixed in separate processes after idle. Inspect Safari and login separately for render-pipeline rejection. Indexed batching still needs coverage.
- R61 adds a padded premultiplied BGRA Core Image readback and cumulative CPU firmware readback, GMU busy time, vote residency, thermal and display counters. Requested GPU levels are not measured clocks.
- R47 temporary GPU client delivered 1870 and 2873 frames at 1080p120 and 1418 frames at 1440p60 with zero CPU scaling copies. These windows had different motion and idle durations. The original rotation service was restored.
- R46 on device. WindowServer queue head 6377 was observed for 51.063 to 68.843 ms with depth three, GPU at 1000 MHz and first-tier CPU/GPU caps. Two Metal runs verified 262144 floats each. Core Image and 10782720 anonymous mirror pixels had no mismatches.
- R46 --test-mirror on the R45 Adreno 840 verified 10782720 external pixels across both slots and both layouts in anonymous memory with zero panel or guard errors. The optional extended presenter grants one inactive slot per sequence. Live scanout import and latch are pending. DCVS separates short idle resumes from touch, queue, busy and burst boosts.
- R42 normal boot counted 1200 BGRA swaps, 1162 GPU and 38 CPU, direct 0. The R42 Metal probe reported TU\_DEBUG=sysmem. Render-mode accounting was disabled. R43 can sample completed full-size BGRA frames before retirement in the isolated mirror test, using a copy to the unscanned external slot.
- R45 on a 3040x1904 desktop, 13 groups of 120 mirror offers. The mean source cache flush took 1110 us and offering the scaled frame 1912 us. Waiting on CTL1 averaged 9113 us on a separate worker. Do not add this time to primary swap latency.
- R42 adds dp-scanout to the same diagnostic tool. The test uses two CPU-filled BGRA surfaces at 7680 bytes per row. Successful link training alone cannot establish that either GPU-rendered or WindowServer pixels were displayed.
- The optional R41 dp-pattern subcommand sends an IOKit request before acquiring any Metal device. A successful return only means the DP worker accepted the request. The test does not measure GPU rendering or desktop scanout.
- The dependency graph includes Adreno740 for the shared interface. The device archive supplies the A840 implementation. An on-screen desktop does not establish Metal acceleration.
- A device-local patches/mesa directory previously shadowed the framework patch module. The staging script uses the framework checkout.
- R7 refused the Metal probe and iconservicesagent with 15 active clients. Quitting System Settings released two windows and the identical probe obtained NativeBridgeMetalDevice, Adreno 840. A 256x256 render clear and three 262144-element compute passes matched the CPU reference. Both released slots were used again after reopening Settings.
- R8 tb-gpu=1 keeps the low 4 GiB reserved on the 36-bit SMMU, then assigns four 4 GiB, sixteen 2 GiB and twelve 1 GiB client windows. The 32-bit path retains the original four windows.
- With 20 clients active on R8, the Metal test acquired index 20 and its render and three compute comparisons passed. R9 reached 21 clients with 2419 submissions retired out of 2419 issued.
- The baldur-rotate --test run on R9 used the Adreno 840 on anonymous pages and verified 5788160 pixels plus row padding with zero differences. Mean time was 1615 us across 120 frames, with one source import. This excludes the real swap and panel.
- On R9, the sheng settings probe rendered all 28 NSWorkspace icons. ISIcon at 24 points and 2x with ignoreCache returned fully transparent images for 15 of those. The Core Image blur probe completed with 4096 visible pixels and no nonfinite values.
- R10 with ci-mps=0 returned the identical PNG until the per-user com.apple.iconservices index was moved aside and the agent restarted. Two consecutive runs showed all 56 images with visible pixels and the operator confirmed the actual sidebar was restored. The system icon store and Metal caches were left intact.
- R11 retained the corrected icons across reboot. All 56 images passed again, the PNG matched the previous successful test byte for byte and the operator confirmed the visible icons.
- On R21 the 2048 SMMU tables ran out before the 48-client cap. R27 adds tables in 64-page slabs up to the 36-bit aperture. Four independent client windows completed two passes of 2048 sparse mappings and frees. Tables reached 2728 of 2752 and Safari still showed the same 3840x2160 test JPEG.
- R27 Preview separately failed to compile the Core Image clamp kernel. The default Metal request could not resolve CIKernelMetalLib.h. Supplying the running OS header produced all 262144 expected values on Adreno 840.
- R27 at 3040x1904 and 2x scaling used the tiled transpose on the same physical scanout. The 120-frame offscreen mean dropped from 1471 to 894 us. Both directions and the 7616 and 7680 byte strides matched. Live steady-state rotation averaged about 1.2 ms versus 1.8 ms for scalar in the display-link test.
- R28 removed the per-submit temporary allocations and checks the submitted handle before the address lookup. On R30 the sampled 500-IB batches all used the fast lookup. User-client fence waits can still exceed 49 ms during interactive use.
- R29 passes the two Core Image compiler defines and returns argument and result metadata for generated stitchable functions. Preview and Safari displayed the 3840x2160 Golden Gate JPEG on both R29 and R30. Two R30 CI checks matched all 4096 pixels. Three Metal compute passes matched all 262144 elements each.
- R29 and R30 differ only in the two boot menu refresh settings within the uncompressed payload. At vsync=120, 254 of 600 consecutive swap samples spanned two DSI counts. At vsync=165 two steady R30 windows had 597 and 598 one-count intervals and zero two-count intervals out of 600. Both interfaces still counted about 120 Hz.
- R31 queried 3040x1904 BGRA8 optimal images in two independent Turnip processes. FDL reported 94208 bytes of metadata by default and zero with noubwc. This check did not bind or submit either image. An earlier R30 comparison lost connectivity and did not establish compressed rendering performance or stability.
- R34 repeated the unbound image query. Physical 1904x3040 needs 7680-byte UBWC pitch with a 0x18000 pixel offset. The 3392x2400 reference uses 13568 and 0x26000. Current Y700 linear scanout uses pitch 7616. No compression workload was submitted.
- R34 compared polling with on-demand MDSS interrupts. A 600-swap interval took 5007 ms polling and 5000 ms with interrupts. The latter observed 600 edges for 600 requests without timeout. The display-link callback P95 was 8.37 ms in that run.
- R35 booted with tb-wr=1. Of the first 13500 GPU submissions, 13499 included a manifest and 13479 passed the completeness checks. Of the first 5400 pre-rotation samples, 5044 were idle, 310 had a pending write candidate on matching sampled pages, 41 only had other work, and 5 were lock-busy. R37 adds 16 and 48 ms queue-head observations with BR and BV progress and sampled frequency votes. R38 also tags pending work with the first observed source offer, newest potential writer and queue tail. Three page samples cannot exclude aliasing and never authorize early retirement. On R38 the WindowServer queue heads 147 and 148 held for at least 49.290 and 48.456 ms. BR read positions stayed at 1552 and 1600, both BV sequence deltas were zero and neither head had a rotation match. Subsequent work retired past 236 while WindowServer stayed at 85 submissions. Two steady R35 600-swap intervals had no pending candidates. In each, both DSI links advanced one count per swap in 5000 ms.
- The R30 native panel exposed MaxNumLayers=1 and census-only, direct=0. The isolated Turnip BGRA test ran 73 passes per case. Automatic mode used sysmem for all single-draw passes and GMEM for 71 of 73 passes with 24 blended draws. All tested images matched, including the first and last readbacks in forced sysmem and forced GMEM modes.

### Completion criteria {#gpu-completion}

- GPU firmware loads through the addon, PM4 submissions complete over 4 KiB GPU SMMU mappings, fences signal and a known frame renders and presents.

### Current limits {#gpu-limits}

- R176o applied the six stock GPUCC requests. Bit 0 remained clear at 9008, 90bc and 8060. R175t3 reset after PERF\_CLR. Checks with GX held cannot establish power-off or CP recovery.
- R8 through R11 had a 32-client limit. The tb-gpu=2 setting now allows 48. The R13 test reached 36. A client count is not a performance measurement.

### Next action {#gpu-next_action}

- Check clock readback semantics, interconnect and concurrent accesses at the GMU fence boundary. Keep PERF held until controlled collapse and recovery are verified.
- Correlate matching write candidates with the actual rotation submission, completion and both link latches. Page samples alone cannot authorize early reuse. Confirm rollback and retention before rotating into alternate surfaces. Preserve single-layer fallback for unsupported formats.

### Evidence {#gpu-evidence}

- `source`: [Provides A840 hardware setup and GPU clock requests.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurA840/BaldurA840Core.c)
- `source`: [Validates the legacy access manifest when writer observation is enabled.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurA840/BaldurA840Uc.cpp)
- `source`: [Maps the catalog archive to the A840 builder.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/board.toml)
- `source`: [Records the TB323FU firmware source and four SHA-256 digests.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/proprietary-files.txt)
- `source`: [Stages Turnip inputs for m2v.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/stage-baldur-a840-mesa.py)

## Network {#network}

`implemented`

Components: `QcaBluetooth`.

### Hardware and dependencies {#network-inputs}

- WCN7860 Wi-Fi on PCIe0 with a 128 MiB DMA pool at 0xb0000000. Bluetooth uses QUP3 SE5 HSUART \(SPI 587, SID 0x04c3\).

### Configuration {#network-configuration}

- macOS 27.3 \(26C5035r\) sets wifi=3 and bluetooth=1 and includes both userspace builders. iPadOS 27 selects QcaBluetooth but leaves the runtime hooks unset.

### Procedure {#network-procedure}

- Check PCIe link, firmware reads, DMA and interrupt counts before testing Wi-Fi traffic.
- Check UART initialization and HCI responses before pairing.

### Development findings {#network-findings}

- R177p \(records/2026-12-28-r177p.md\) 前三轮唤醒网关与构建机 12/12。第四轮首次查路由失败，自动恢复后另测 4/4。三轮出现 reason=6，发送错误 3→28。额外重复开启六次保持连接，错误不增。蓝牙睡眠应答 1512–1515 ms。
- R177o1 \(records/2026-12-28-r177o1.md\) 四轮休眠后 SSH 均可用，16 次网关及构建机回包检查通过。后三轮曾断链后自动重新加入，发送错误增加 24。另做六次重复开启，均保留关联且收到回包。蓝牙应答 1513 至 1516 毫秒。
- R177n \(records/2026-12-28-r177n.md\) 休眠后出现 SSH 不可达，后三轮唤醒后 en0 都报告 active，仍需手动重连。Wi-Fi 自动恢复未通过。蓝牙应答 1511 至 1513 毫秒。
- R177m \(records/2026-12-28-r177m.md\) 四次接电定时休眠后 SSH 均可用，蓝牙睡眠应答 1512 至 1514 毫秒。
- R177l \(records/2026-12-28-r177l.md\) 常规四次蓝牙应答为 1512 至 1515 ms。36 秒休眠后 SSH 重连，原内核和本地命令退出码已核对。
- R177k \(records/2026-12-28-r177k.md\) 蓝牙键盘已连接。BTLEServer 约 1 秒，另有 bluetooth.sleep 1513 至 1516 ms，观察到 HIDProfile 等待超时和蓝牙输入唤醒。未禁用服务。
- R177j \(records/2026-12-28-r177j.md\) 第八轮系统记录 netbiosd 正常退出后仍等待其应答。常规四轮蓝牙每次耗时 1512 至 1514 ms，分开追踪。
- R177i \(records/2026-12-28-r177i.md\) 四轮蓝牙休眠通知耗时 1512 至 1515 ms，第二轮 HID 模式等待超时发生在 30 秒等待之后，分开追踪。
- R177 \(records/2026-12-28-r177.md\) 60 秒 SS3 期间原 SSH 断开。本地脚本完成，恢复后重新连上，设备启动时间未变。
- R175s \(records/2026-12-27-r175s.md\) During 28 s Bluetooth sleep timeouts, bluetoothd was waiting for Wi-Fi and airportd for location services. After restoring CoreTime scalar and paired clock reads and the per-boot offset, locationd kept one PID and sleep acknowledgements took 1512 to 1516 ms in four trials. Accessory reconnect remains open.
- R164 adds R11 Wi-Fi RX bpf\_tap\_in in wuji\_wifi\_net.cpp \(live TB323FU tcpdump -i en0 -Q in -y EN10MB -nne -c 4 icmp captured 4/4 inbound ICMP replies with 0 kernel drops\) and R09 Bluetooth per-handle connection accounting in wuji\_bt\_proto.&\#123;h,c&\#125; + wuji\_bt.cpp \(backed by expanded check-baldur-bt.py, live State: On over UART\). See records/2026-12-26-r164.md.
- R163 fixes MiWiFi IPv4 ARP expiry blackout \(removes gLastTxMs GARP suppression + adds 25 s DHCP Option-3 gateway ARP probe in wuji\_wifi\_net.cpp\), removes duplicate macOS bpf\_tap\_out, restores IFCAP\_SKYWALK en0 Ipkts counters and upgrades to ifnet\_input\_extended, fixes -14 B byte accounting + 15-frame bulk-refill backoff + pDmaSync/dmaReady/workerSleepMs races in wuji\_wifi\_stage2.cpp + dma=used/arena peak telemetry in wuji\_wifi\_dma.h, and hardens wuji\_bt.cpp. Live TB323FU verified 90/90 \(0.0% loss, 6.168 ms avg\) gateway ping under full CPU+GPU load, 180 s router/WAN soak with Bilibili HTTP 200 in 0.14-0.17 s, single TX per packet in tcpdump, en0 Ipkts=10998 Ierrs=0, dma=50520/131072KiB peak=50520KiB oom=0, and Bluetooth State: On discovering 3 BLE devices. See records/2026-12-26-r163.md.
- R159/R160 refactors wuji\_bt\_proto.&\#123;h,c&\#125; and wuji\_bt.&\#123;h,cpp&\#125; to harden BLE scan/connection state transitions and IBS wake handling, backed by host ASan/UBSan suite scripts/check-baldur-bt.py. Live TB323FU R160g verified Bluetooth State: On \(C6:43:2E:31:0D:DC, v36152 c0, 2 nearby BLE devices discovered\) and Wi-Fi 0% packet loss \(13.477 ms avg\). See records/2026-12-26-r159.md and records/2026-12-26-r160.md.
- R158 tracks Bluetooth activeConns from HCI events to suppress 0xFE IBS sleep while active links are open under coldHold. See records/2026-12-25-r158.md.
- R157 serializes WCN7860 Wi-Fi stage1/stage2 bringup behind ADSP cold-boot via baldur\_adsp\_boot\_state\(\) \(up to 6000 ms wait, rollback baldur-adsp-wifi-ser=0\). Live TB323FU boot \#1 confirmed Gen3 x2 \(13 ms\), stage=4 err=0, and Bluetooth Brahma FW ready alongside zero-race ADSP boot \(896 ms\). See records/2026-12-25-r157.md.
- R151/R152 device-verified Bluetooth cold-boot Session 1 with zero HCI timeouts \(0c03/1001/2041/2042 status=00, State: On, C6:43:2E:31:0D:DC, v36152 c0, nearby BLE discovery confirmed\) and Wi-Fi en0 IPv4 \(16.9 ms\) + IPv6 \(20.1 ms\) with 0% loss and 0 TCP retransmits. See records/2026-12-25-r152.md.
- R151 sizes the ath12k DMA pool to 12 MiB, fixes eGPIO 204, clears PCIe ASPM L0s/L1, adds 3x50 ms link debounce, flushRx\(\), default-off aggressive PS and 25 s GARP idle keepalive \(rollbacks wifi-ps=1 and wifi-keepalive=0\); Bluetooth adds Brahma H4 0x31/0x32 peri event parsing, default coldHold, pre-BT\_EN UART pin setup, and 2 s 0x2041/0x2042 self-heal. See records/2026-12-25-r151.md.
- The Wi-Fi loader searches modem\_a then modem\_b on UFS LUN 4 through the read-only board adapter.
- R3 generated different addresses for IOEthernetController and wlan\_mac.bin. R5 uses wuji\_wifi\_board\_mac for both and retries controller attachment before reporting readiness.
- R5 acquired a DHCP lease. Confirmed matching en0 and neighbor addresses, two gateway replies, an external HTTPS 200 response and an inbound SSH session with live logging.
- R5 honors wifi=3 for the Bluetooth coexistence wait. Power-up and opening cu.BLTH succeeded but bluetoothd timed out waiting for Reset \(0x0c03\) and Read Local Version \(0x1001\), then restarted repeatedly.
- R6 tb-bt=1 continued to accept two HCI commands per session. RX remained at 49, TX/RX DMA at 1364/130 and IRQ at 1508 for multiple sessions. Additional periodic wakeups alone did not restore the transport.
- R7 first stalled at LE Set Extended Scan Parameters \(0x2041\) after 0x2035. In session 8 the transport stopped draining and tb-bt=2 tried one restart. Session 9 returned real reset and version completions, and System Profiler reported Bluetooth On via UART for several minutes. Pairing remains untested.

### Completion criteria {#network-completion}

- Wi-Fi associates and passes traffic in both directions. A Bluetooth peripheral pairs and reconnects.

### Current limits {#network-limits}

- Bluetooth cold initialization is inconsistent. Pairing, reconnection and Wi-Fi sleep and wake need separate checks.

### Next action {#network-next_action}

- Compare tb-bt=1 HCI, DMA, IRQ and wake counts at session open and close against bluetoothd timeouts. Verify the same Wi-Fi connection after wake.

### Evidence {#network-evidence}

- `source`: [Connects the Wi-Fi and Bluetooth startup calls to the board and exports LUN 4 reads.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurWireless/BaldurWirelessGlue.cpp)
- `source`: [Selects the modem slot and reads the firmware store.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurWireless/wuji_wifi_stage2.cpp)
- `source`: [Derives en0 hardware address before the parent starts, using the wireless board helper.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurMacos27Services/BaldurEthernet.cpp)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- ADSP AudioReach, primary MI2S clocks, two AW882xx speaker amplifiers and the WCD9395 microphone codec.

### Configuration {#audio-configuration}

- macOS 27.3 \(26C5035r\) requests adsp=2 and audio=2 and packages BaldurAudio.driver for CoreAudio. The iPadOS 27 runtime omits the HAL builder.

### Procedure {#audio-procedure}

- Check ADSP firmware startup and GLINK registration, then verify MI2S clocks and amplifier IDs.
- Test stereo playback and microphone capture separately.

### Development findings {#audio-findings}

- R177p \(records/2026-12-28-r177p.md\) 睡前和睡后 48 kHz 双声道静音样本播放成功。
- R177o1 \(records/2026-12-28-r177o1.md\) 睡前和唤醒后 48 kHz 双声道静音样本均播放成功。
- R177n \(records/2026-12-28-r177n.md\) 睡前和唤醒后 48 kHz 双声道静音样本均播放成功。
- R177m \(records/2026-12-28-r177m.md\) 睡前和唤醒后 48 kHz 双声道静音样本均播放成功。
- R177l \(records/2026-12-28-r177l.md\) LP0 只在冷启动投票成功且无致命状态的首次交接时撤销。静音样本旧版、冷启动、睡后分别完成 257、254、243 个周期，DSP 状态 0，无丢弃，out\_late 均增加 4。
- R177k \(records/2026-12-28-r177k.md\) 常规四轮 ADSP 入睡和恢复各四次通知完成。前后 48 kHz 双声道静音样本播放成功。
- R177j \(records/2026-12-28-r177j.md\) 改为应用完成清理后再通知 ADSP。常规四轮入睡和恢复各四次发送完成。前后 48 kHz 双声道静音样本播放成功。
- R177i \(records/2026-12-28-r177i.md\) 四轮休眠后恢复，前后 48 kHz 双声道静音播放通过，三轮 SS3 内核窗口内 ADSP 全程休眠。
- R177h2 \(records/2026-12-28-r177h2.md\) 四次入睡和恢复均完成 ADSP 本地通知。内核区间 ADSP 休眠占三轮 SS3 的 99.9604%。前后 48 kHz 双声道静音播放成功。
- R177g \(records/2026-12-28-r177g.md\) 四次入睡和四次恢复完成本地 ADSP 通知。前后 48 kHz 双声道静音样本 afplay 均返回 0。未测扬声器听感。
- R177b \(records/2026-12-28-r177b.md\) ADSP 请求前后 DDR\[2\] 从 0x2119e3b3 变为 0x21000400，交接后保持该值。未改音频路径。
- R175s \(records/2026-12-27-r175s.md\) ShengAudio was active at 48 kHz with one input and two outputs before and after four timed sleeps. A one-second silent PCM playback returned success on both sides. Physical output and microphone capture were not measured.
- R173 migrates ADSP PAS IPCC signaling and IRQ delivery in wuji\_adsp\_pas.cpp / BaldurAudioGlue.cpp onto the shared BaldurIpcc SPI 246 hub so ADSP AudioReach and CDSP Hexagon HTP v81 NPU coexist cleanly on the single hardware IPCC interrupt line \(live-verified on TB323FU R173k: hub=148/0/0\). See records/2026-12-27-r173.md.
- R164 applies R10 hardening across BaldurMicHw.cpp, wuji\_audio.cpp \(linkEpoch / stream lifecycle\), and wuji\_aw88480\_proto.c \(ACF validation bounds\), live-verified on TB323FU. See records/2026-12-26-r164.md.
- R163 hardens wuji\_audio.cpp error/lifecycle paths and live-verified afplay playback on TB323FU under VM16K. See records/2026-12-26-r163.md.
- R158 adds micGraphPrepared tracking in wuji\_audio.cpp so WCD9395 dual mic capture restarts cleanly after the 2 s idle stop timeout; live TB323FU verified StartInput 1.2 s \(delta\_in=53760\) -&gt; StopInput 3.5 s idle -&gt; StartInput 1.2 s \(delta\_in=55680, fault=0x0\) plus post-5x-sleep/wake afplay OK. See records/2026-12-25-r158.md.
- R157 brings up full-duplex WCD9395 dual analog microphone capture \(AMIC1+AMIC4, baldur-mic=0/1/2 default 2\) and explicit ADSP/WCN cold-boot serialization \(baldur\_adsp\_boot\_state, stagger=300 ms, boot-1 ADSP 896 ms, wq=0, AW88461 acf=74/74\). Adds vreg\_bob1 \(B1B\_E0\) voting before GPIO 161 reset release, BaldurMicHw.cpp \(SoundWire swr2 0x07630000 port=3 lane=1 SI=3 mask=0x5, WCD9395 MICBIAS1/4 1.8 V, ADC1/3 +22.5 dB, 4.8 MHz ADC\_LP, LPASS TX Macro 0x06AE0000 DEC0/1 +10 dB with 10-pair decimator tuning\), AudioReach CODEC\_DMA\_SOURCE TX\_CODEC\_DMA\_TX\_3 \(2ch 48 kHz -&gt; 0xD0010000 -&gt; ShengAudio inRing\), and fixes WUJI\_AR\_OP\_READ\_DONE offset=0. Live TB323FU verified boot-1 full-duplex capture \(2020+ buffers, peakL=11303, peakR=14053, exact 48000.0 Hz, dc=-0.16 LSB, 1 kHz speaker-to-mic acoustic FFT -83.10 -&gt; -12.60 dBFS = +70.50 dB jump / +56.50 dB SNR\) and user confirmed microphone OK. See records/2026-12-25-r157.md.
- R156 adds AW\_CFG\_HDR\_VER\_0\_0\_0\_1 \(64-byte DDE, data\_type=4, 0xFF sentinel\) parsing in wuji\_aw88480\_proto.c alongside v1.0.0.0 and adapts wuji\_adsp\_pas.cpp / wuji\_audio.cpp for VM16K. Live TB323FU loaded acf=74/74 across all 3 boots \(L/R=0x2308, vol=82%, att=127, afplay exit 0\) and user confirmed speaker volume pumping is completely resolved. Boot 1 hit a transient ADSP/WCN cold-boot race \(stage=-11 err=-60\) while boots 2/3 came up cleanly \(801/785 ms\); explicit ADSP/WCN serialization queued for R157. See records/2026-12-25-r156.md.
- R155 live ShengAudioDiag \(offset 2048\) proved CoreAudio + ADSP AudioReach PCM delivery has 0 errors \(writes=819, overlaps=0, gaps=0, out\_holes=0, late\_drops=0, vol\_milli=1000\), while root-causing user-reported speaker volume pumping to acf=0/0 on AW88461 \(PID 0x2308\): TB323FU aw882xx\_acf.bin uses AW\_CFG\_HDR\_VER\_0\_0\_0\_1 \(64-byte DDEs, 74 factory Boost/MPD/PSM/BOP/NGCTRL registers\), whereas wuji\_aw88480\_acf\_extract\_music\(\) only parsed v1.0.0.0 \(96-byte DDEs\). Queued for R156. See records/2026-12-25-r155.md.
- R153 fixes wuji\_adsp\_pas.cpp to check both wuji-wifi and wifi=3, adds adsp-stagger-ms \(default 3000 ms, rollback 0\) waiting for baldur\_a840\_ready\(\) + 2.5 s Wi-Fi settle, extends SMP2P READY wait to 10000 ms, and deploys updated BaldurAudio.driver \(99bc1493\). Device-verified on Y700: stagger=2500ms \(gpu=1 wifi=1\), 0 SCM waitq retries, smp2p-up ready=918 ms, AudioReach handle=0xb09773a8, afplay exit 0 \(0x77686174 cleared\), AW88480 L/R active at att=109 / vol=86% \(+7.5 dB over R151; subjective loudness recheck pending user playback\). See records/2026-12-25-r153.md.
- R151 device-verified ADSP AudioReach \(ready=763 ms, handle=0xb09773c8\) + Primary MI2S + dual AW882xx \(0x2308, L/R st=3 sysst=0x0211\) audible music playback on Y700 speakers, but low volume due to initVolPct=40% and -10%/octave HAL double attenuation \(vol=1%, att=480\). R152 raises initVolPct to 88% \(att=100, preserving -6 dB cap\) with gentle -2 pct/octave floored at max\_pct/2; audible recheck pending R153 fix for wuji\_adsp\_pas.cpp:561 wifi stagger miss on EDL cold boot \(stage=-11 err=-60\). See records/2026-12-25-r152.md.
- R151 updates AW88480 protocol handling \(including 0x2308 guard and external I2C4 bypass\), ADSP PAS/GPR checks \(preserving no PAS\_SHUTDOWN\), and CoreAudio BaldurAudio.driver \(built and strict-signed as arm64e 4096-page Mach-O on M4 Max\). Passed ASan/UBSan audio checks in scripts/check-baldur-r151.py. See records/2026-12-25-r151.md.
- The board releases the codec reset on GPIO 161 and starts the audio worker before ADSP startup to register the adsp\_apps channel in time.

### Completion criteria {#audio-completion}

- Both speaker channels reproduce the 48 kHz test signal, the microphone records a sample, and streams restart cleanly.

### Current limits {#audio-limits}

- Both AW88461 stereo speakers \(acf=74/74\) and WCD9395 dual analog microphones \(AMIC1+AMIC4\) are live-verified on TB323FU; sleep/wake audio resume and USB-C headset/jack routing remain to be verified.

### Next action {#audio-next_action}

- Verify audio playback and microphone stream resume across display sleep/wake cycles and long-duration calls.

### Evidence {#audio-evidence}

- `source`: [Orders codec reset, audio worker startup and ADSP startup.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurAudio/BaldurAudioGlue.cpp)
- `source`: [Builds the CoreAudio plug-in from hal/.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/build-baldur-audio-hal.py)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- RPMh regulator votes, SPMI v8 PMIC access, TLMM, and SCMI performance domains for the two Oryon clusters.

### Configuration {#power-configuration}

- The board sets vmm-present=1 and sleep-disabled=1. macOS 27.3 \(26C5035r\) includes BaldurPlatformIpc. The iPadOS 27 archive list omits it.
- Hephaestus Thermal is a separate macOS application. It checks the backlight service for version 1 of the thermal interface before requesting a change. The GPU policy uses the CPU temperature as a fallback when GPU sensor readings are unavailable. The client verifies its service version before updating either threshold.

### Procedure {#power-procedure}

- Compare usb=0 with usb=1 on the macOS override. Leave the eUSB2 repeater in its inherited state unless explicitly testing usb-repeater=1.
- Check platform IPC initialization, then compare requested and reported performance levels for each cluster. Track display blanking separately from system sleep.
- Build the application with sh scripts/build-hephaestus-thermal.sh on macOS. On a matching kernel, compare each requested setting with the returned status and record which sensor supplied the GPU reading.

### Development findings {#power-findings}

- R177p \(records/2026-12-28-r177p.md\) 四次定时唤醒成功。三次 SS3 内核窗口 APSS 合计 99.2601%，WFI 对照 0%。唤醒后离电混合测试 57 秒读 12 次，电池端折算 1.794–8.475 W，含重复值。待机功耗和续航未测。
- R177o1 \(records/2026-12-28-r177o1.md\) 四轮定时唤醒均恢复。三轮 SS3 内核窗口 APSS 合计 99.2809%，WFI 对照为 0%。ADSP、CDSP 100%，SoCCP 85.4831%。离电功耗未测。
- R177n \(records/2026-12-28-r177n.md\) 四次休眠均唤醒，三轮 SS3 内核窗口内 APSS 合计 99.2604%，WFI 为 0%，ADSP、CDSP、SoCCP 均为 100%。接电，离电功耗未测。
- R177m \(records/2026-12-28-r177m.md\) 四次定时休眠均恢复。三轮 SS3 内核窗口 APSS 合计 99.2607%，WFI 对照为 0%，音频与计算 DSP 均为 100%。接电，未测离电功耗。
- R177l \(records/2026-12-28-r177l.md\) 常规四轮和满电三轮均恢复。充电收尾四轮 SoCCP 每轮重新进入 7 次，满电后为 2、0、2 次。未测离电功耗或整机深睡。
- R177k \(records/2026-12-28-r177k.md\) 双进程提前注销试验 f 到 9 从 R177j 的 30005.260 ms 降至 1102.039 ms。最后注销 1714.662 ms，正常慢应答保留至 1660.380 ms，无缩短系统等待时限。 快速四轮恢复。实机 netbiosd 注销 2.328 ms 后完成本阶段，累计 13 次睡眠恢复，2 次在此之前取消。
- R177j \(records/2026-12-28-r177j.md\) 四轮常规、四轮快速均恢复。常规 f 到 9 耗时 7.059 至 20.224 ms。第八轮 30005.011 ms，等待已退出的 netbiosd。保持应用原有等待时限。
- R177i \(records/2026-12-28-r177i.md\) 三轮 SS3 共 54 次，APSS 休眠占内核区间 99.2766%，WFI 对照为零。四轮均恢复，第二轮入睡前 f 到 9 耗时 30.004672 秒。整机深睡和离电功耗未验证。
- R177h2 \(records/2026-12-28-r177h2.md\) 三轮 SS3 合计 54 次，APSS 休眠 35.728515 秒，占内核测量区间 99.2653%。普通等待对照为零。含准备恢复的 DDR 547 MHz 占 95.7563%。aosd、cxsd、ddr 未增长，离电功耗未测。
- R177g \(records/2026-12-28-r177g.md\) 接电四轮定时唤醒后 adsp\_sleep=1/0/4，adsp\_wake=1/1000/4。ADSP 次数 78 至 95，aosd、cxsd、ddr 仍未增长。
- R177f \(records/2026-12-28-r177f.md\) 接电四轮定时唤醒，SS3 返回 24、6、24 次，WFI 0 次。aosd、cxsd、ddr 无增长。
- R177e \(records/2026-12-28-r177e.md\) 接电四轮，SS3 24、6、24 次，WFI 对照 0 次。休眠和唤醒组使能均为 0，aosd、cxsd、ddr 无增长。
- R177d \(records/2026-12-28-r177d.md\) 接电三轮 12 秒定时唤醒，两轮 SS3 共 48 次，WFI 对照 0 次。aosd、cxsd、ddr 无增长。
- R177b \(records/2026-12-28-r177b.md\) SS3 六轮 84 次，WFI 对照零次。500、1000、2000 毫秒检查周期下 APSS 休眠占比 98.9472%、99.4316%、99.6762%。RPMh 三域无增长。未测离电功耗。
- R177a \(records/2026-12-28-r177a.md\) 接电 SS3、WFI、SS3 三轮各 12 秒，APSS 与 CPUCP 的计数增量都为 24、0、24。RPMh 三域均无增长，未测离电功耗。
- R177 \(records/2026-12-28-r177.md\) 接电 SS3 三轮 5007、12007、60007 毫秒，CPUCP 实际进入 10、24、120 次。WFI 两轮均为零，RPMh 三项均无新增。未测离电功耗。
- R176z \(records/2026-12-28-r176z.md\) 接电 SS3 12007 毫秒，24 次正常返回。保留 GPU\_SET 测 PERF。未量到实际低功耗驻留。
- R176y \(records/2026-12-28-r176y.md\) 保持 GPU\_SET 测 PERF。恢复 200 MHz 后接电 SS3 实睡 12007 毫秒，24 次正常返回。未测两档功耗。
- R176x \(records/2026-12-28-r176x.md\) 避开 CDSP 临时升档，APPS 对 CX、MX 的电源请求均为索引 6、档位 256，未改写。SS3 12007 毫秒，24 次返回，唤醒后 16 次计频切换正常。
- R176w1 \(records/2026-12-28-r176w1.md\) 接电 SS3 实睡 12007 毫秒，24 次正常返回。双核 Linux 在息屏和唤醒后各通过 14 例。
- R176v2 \(records/2026-12-28-r176v2.md\) 保持内屏共用 L11B，按顺序申请并逆序释放后摄 L10B/L7B/L6B。接电 SS3 实睡 12007 ms，24 次返回，唤醒后两路彩条通过。
- R176u1 \(records/2026-12-28-r176u1.md\) 模式 3 三轮息屏 15 次采样均为 GX 1、带宽 0，唤醒 15 次均为 15/11。接电 SS3 12007 ms、24 次返回。未测整机功耗。
- R176t \(records/2026-12-27-r176t.md\) 接电 SS3 实睡 12007 ms，24/24 次返回。息屏计算 10 组单核与双核往返中位数 935.022 和 510.154 ms。未测功耗。
- R176r \(records/2026-12-27-r176r.md\) 接电 SS3 12007 ms，24 次底层返回，零错误和短返回。唤醒后两种位深播放均正常。
- R176q1 \(records/2026-12-27-r176q1.md\) 接电 SS3 12007 ms，24 次底层返回，零错误及短返回。池中内存跨睡眠复用成功。
- R176p1 \(records/2026-12-27-r176p1.md\) 接电 SS3 12007 ms，进入和唤醒各一次，24 次底层返回，零错误及短返回。
- R176o \(records/2026-12-27-r176o.md\) 接电 SS3 连续三进三出，累计 72 次底层返回，零错误、零短返回。未测离电和实际节电量。
- R176n \(records/2026-12-27-r176n.md\) 接电 SS3 进出各一次，24 次返回无错误，独立时钟差增加 12007164.62 µs。两次正常启动恢复前次心跳。
- R176m \(records/2026-12-27-r176m.md\) 接电 SS3 返回 24 次无错误，补时 12.007178 秒，安装版前后各 10 次通过。
- R176k1 \(records/2026-12-27-r176k1.md\) 接电 SS3 进出各一次，24 次底层返回零错误，补时 12.007172 秒。普通心跳头多位损坏尚未恢复。
- R176j \(records/2026-12-27-r176j.md\) 接电零带宽档进入 SS3，24 次返回无错误，补时约 12.007175 秒。40 次息屏 VM 请求 CPU 下限，退出后撤销。
- R176i \(records/2026-12-27-r176i.md\) 零带宽档接电 SS3 定时唤醒 1 次，24 次返回无错误，时钟补偿约 12.007145 秒。
- R176h \(records/2026-12-27-r176h.md\) 临时 CPU 频率请求退出时撤销，保留电池和温度限制。零带宽档请求 SS3，接电补时约 12.007179 秒，24 次正常返回。
- R176g \(records/2026-12-27-r176g.md\) 零带宽投票状态请求接电 SS3，24 次正常返回，补时约 12.007405 秒。实际节电量未测。
- R176f \(records/2026-12-27-r176f.md\) 接电 SS3 补时约 12.007205 秒，返回 24 次零错误。8 核、SSH、165 Hz 档及 RM 中断均恢复，GX 保持供电。
- R176e \(records/2026-12-27-r176e.md\) 接电 SS3 补时约 12.007168 秒，24 次返回无错，8 核、SSH、165 Hz 和熄屏前摄彩条恢复。GPU 保留 PERF。
- R176d \(records/2026-12-27-r176d.md\) 接电 SS3 补时 12.007199 秒。恢复后使用已安装的命令行和两个示例再次交替运行 25 轮。熄屏前摄 64 帧、系统 Metal 和 165 Hz 内屏正常。
- R176c1 \(records/2026-12-27-r176c1.md\) 接电整机 SS3 后内屏和相机工作正常。自动调频、内存自动模式、GPU 供电保持与 IRQ 模式均恢复。
- R176b \(records/2026-12-27-r176b.md\) 接电 SS3 补时 12.007156 秒，24 次 SS3 返回无错误。8 核、内屏、SSH、Metal 和虚拟机正常。
- R176a1 \(records/2026-12-27-r176a1.md\) 接电 SS3 后再取 32 帧，内屏恢复 165 Hz，ur=0/0。
- R176 \(records/2026-12-27-r176.md\) AC 供电 SS3 定时 12 秒，补时 12.007146 秒，24 次正常返回。8 核、SSH、内屏 165 Hz、Metal、前摄彩条和来宾恢复。
- R175z1 \(records/2026-12-27-r175z1.md\) 接电 12 秒 SS3，24 次正常返回，8 核、SSH、内屏 165 Hz、Metal、前摄彩条与单 vCPU 来宾均恢复。
- R175y \(records/2026-12-27-r175y.md\) Six screen-off RAW10 trials took 0.39 to 0.45 s per entire probe. All eight screen-on probes took 0.23 s each, including one after SS3. Timed SS3 credited 12.007163 s with 24 normal returns and 165 Hz recovery.
- R175x \(records/2026-12-27-r175x.md\) SS3 0x0200c354 credited 12.007150 s, with 24 normal returns. All eight CPUs, 165 Hz display, Metal readback, camera receiver reset and three further RM allocation cycles passed.
- R175w \(records/2026-12-27-r175w.md\) The receiver probe saves PLL0 and the six clock roots and tracks ownership of the twelve gate enables. PON tests now exercise the VM information area descriptor parser. The 12 s SS3 test credited 12.007158 s with 24 normal returns. All eight CPUs, RM discovery, camera reset and the 165 Hz panel recovered.
- R175v \(records/2026-12-27-r175v.md\) SS3 default timer credited 12.007164 s with 24 returns and no errors. Eight CPUs, the 165 Hz panel and SSH resumed. Camera standby and both ID rates passed afterwards. Metal readback had no mismatches.
- R175u \(records/2026-12-27-r175u.md\) Resumed after 12.004507 s and 90.007171 s with 204 cumulative SS3 returns, no short returns or errors. Eight CPUs, display and SSH recovered. The longer sleep broke the existing SSH connection. Restored timer to 12 s. No battery current or physical wake measurements.
- R175t \(records/2026-12-27-r175t.md\) The dedicated polling trial rebooted once after PERF\_CLR. The last verified phase preceded the power sample. GX collapse and rail current remain unverified. On R175t4 a timed 8 s SS3 test had 16 inline returns, zero errors, 8.004522 s of clock credit, all eight CPUs and SSH back online.
- R175s \(records/2026-12-27-r175s.md\) One WFI and three SS3 sleeps restored the panel without a second sleep cycle. The kernel accounted for 36.023814 s of cumulative sleep on the independent continuous-minus-absolute check. Reverted to WFI with the trial 12 s timer. Current draw, key and Hall wake remain unmeasured.
- R175p \(records/2026-12-27-r175p.md\) Applied existing bounded 1.5 s memory hint on evaluation and direct FastRPC runs. Measured floor=1 at process exit and floor=0 three seconds later. Preserved screen-off and low-power restrictions.
- R175m \(records/2026-12-27-r175m.md\) Battery scheduling used during the default tests. An additional test with forced AC scheduling and maximum memory floor produced 28 of 32 MLP wins. Restored automatic scheduling, CPUFreq mode 3 and automatic MEMLAT.
- R175l \(records/2026-12-27-r175l.md\) An idle xHCI read timeout prompted a per-register read budget on the three IMAN words. Five internal standby cycles gated all nine clocks and resumed. No platform sleep claim.
- R175g \(records/2026-12-27-r175g.md\) The optional HAP build registers a compute client with core, bus and HVX votes for the session lifetime. Close releases the client.
- R175f \(records/2026-12-27-r175f.md\) Ten mode 3 wake cycles restored the gated 0x8ff clock set and 165 Hz.
- R173 adds shared IPCC SPI 246 hub \(BaldurIpcc.cpp\), CDSP RPMh proxy voting, TMR flight recorder hardening, read-only modem FAT16 cdsp\_dtb/cdsp allowlist \(BaldurUfsFat.c\), read-only LUN 4 dsp\_a/b ext4 firmware reader \(BaldurUfsSuperExt4.c + baldur\_ufs\_read\_dsp\_fw\), and baldur\_system\_is\_sleeping\(\) + PSCI OSI telemetry in BaldurSleep.cpp / BaldurPowerMgr.cpp / BaldurHardware.h; live-verified on TB323FU R173k powering Hexagon HTP v81 CDSP alongside ADSP \(ipcc=63 hub=148/0/0\). See records/2026-12-27-r173.md.
- R172b / R172c lands native macOS system sleep Phase 1 in BaldurPlatformIpc \(BaldurSleep.cpp, BaldurPlatformIpc.h, BaldurPowerMgr.cpp, build-baldur-platform-ipc.py\) with VM16K 16 KiB-aligned SPMI Observer + TLMM GPIO 65 Hall mappings and deferred 2 s thread\_call init \(live TB323FU hw.baldur\_sleep\_stats: enabled=0 notifier=1 pon\_apid=465 hall=1, platform-sleep=0 boot default preserving 0023 demand sleep while R173 validates platform-sleep=1 and SS3 0x0200C354\). See records/2026-12-27-r172.md.
- R170 / R170b adds PSCI\_SYSTEM\_OFF soft poweroff \(hw.baldur\_poweroff\_ready=1, BaldurBootPowerOffReady=1\), 0023-baldur-demand-sleep-hook.patch + zero-CPU baldur-powerd converting Apple Menu -&gt; Sleep / pmset sleepnow into clean display standby \(exit\_code=0, sleep\_req=258, non-blocking sysctl -a\), power-button short-tap lock+sleep / long-press shutdown dialog state machine, deep screen-off idle saving \(auto 165-&gt;60 Hz DFPS + glitch-free 165 Hz wake restore ur=0/0, auto Prime CPU6/7 PSCI C4 errors=0 across 89,811+ cycles, OPP0 1000 ms poll, GPU 500 ms quiet tick, MEMLAT floor=0, USB 40 Hz, Touch/Buttons relaxed, Battery 30 s powerd throttle, Wave64 \#58 standby fix\), and true Low Power Mode \(auto 165&lt;-&gt;60 Hz via baldur-powerd, CPU 50%/65% hard caps, GPU &lt;=646 MHz + paired BW, dynamic DDR, auto C4 ON\). See records/2026-12-27-r170.md.
- R167 ports Qualcomm CPUCP SCMI MEMLAT \(BaldurScmiMemlatProto.&\#123;h,c&\#125;, BaldurScmiMemlat.cpp, BaldurPowerMgr.cpp, TX 0x18830000 / SRAM 0x1D838000 / doorbell 0x18830104, 11 monitors / 41 freq pairs / 77 xfers, golden FNV-1a 0x3A4A3EAD verified under ASan/UBSan\) with on-demand hw.baldur\_memlat and RW hw.baldur\_memlat\_floor \(0 adaptive / 1 max DDR 5333 / LLCC 1350\). Live TB323FU booted cleanly into phase=2 valid=0x7ff bad=0x0 with exact +11 seq delta \(zero background polling\), scaled DDR dynamically from 547 MHz up to 4780 MHz \(5333 MHz at floor=1\) and LLCC 282 MHz up to 1350 MHz, and cut 64 MiB DRAM pointer-chase latency by -48.7% from R166 395.12 ns down to 202.52 ns \(notes DDR\_QOS\_MOBILE bad=0x780 / qos=0 under load/floor=1 for R168 tuning\). See records/2026-12-26-r167.md.
- R166 adds shared Apps-SMMU context-bank software ownership tracking \(BALDUR\_SMMU\_OWNER\_DPU / BALDUR\_SMMU\_OWNER\_IRIS\) in BaldurPlatformIpc.h / BaldurPowerMgr.cpp to prevent cross-driver CB reuse across DPU and Iris power transitions, confirms 0xAF000000 flight recorder survives R165 -&gt; R166 warm reboot \(prev=heartbeat seq=6739 up\_ms=6830719\), and completes live SM8850P clock + pdp.elf audit \(Small 3.617 GHz full, Prime 4.393 GHz at 2-core ceiling pending PSCI C4 0x00000004, CPU SCMI MEMLAT unported for R167\). See records/2026-12-26-r166.md.
- R165 live-verifies warm-reboot persistence of the 0xAF000000 \(DBI\_Dump NoHob\) flight recorder across R164f -&gt; R165 reboot on TB323FU \(hw.baldur\_last\_flight returned intact pre-reboot heartbeat: prev=heartbeat seq=3764 up\_ms=3830060 cpu\_dC=601 gpu\_dC=393 d0/d1=3629/768 gpu\_cap=1200 tier=0/0 batt=4455mV/0mA ext=1 eff=1 plen=0\), proving ABL does not zero 0xAF000000 on warm reset. See records/2026-12-26-r165.md.
- R164 relocates the persistent panic/heartbeat flight recorder from ABL-zeroed cont\_splash 0xFDEF0000 to 0xAF000000 \(inside UEFI NoHob DBI\_Dump \[0xAA980000, 0xB00F0000\), strictly below XNU DRAM 0xB0000000\) in BaldurPlatformIpc.h / BaldurPowerMgr.cpp / dts/baldur.dts; first boot on R164f observed cold magic=0x00012222 and armed BLFR heartbeat for warm-reboot persistence verification on R165. See records/2026-12-26-r164.md.
- R163 raises adjustable CPU/GPU thermal ceiling to 55..120 C \(default 110/115/120 C, max 120/122/124 C &lt; 125 C critical per kaanapali.dtsi\) across BaldurScmiCpufreqProto/BaldurA840Core and HephaestusThermal.mm, adds lock-free flight-recorder heartbeat/panic hooks \(hw.baldur\_last\_flight, IOResources.BaldurLastFlight\) and kern.unixnu\_power\_mode bridge, and hardens BaldurBattery.cpp. Live TB323FU verified 110/120 C runtime switching \(121/54 EINVAL\), HephaestusThermal reset to default 110 C across reboot, 0 unexpected resets across 3x sustained 120 C CoreMark 8T + Metal Bench \(up to 104.3 C CPU / 85.7 C GPUSS\), and confirmed TB323FU ABL zeroes cont\_splash 0xFDEF0000 on warm reset \(queued for non-splash storage in R164\). See records/2026-12-26-r163.md.
- R162 live-verified physical USB-C charger unplug on TB323FU: BaldurBattery instantaneously transitioned ext=1-&gt;0 / charging=0 \(4392 mV, -2158 mA\) with zero fake PD cooldown and switched CPU scheduling eff=1-&gt;2 \(pm=2 ulk=0 capping E-cores at 2362 MHz while unlocking ulk=1 3629 MHz under heavy scroll at 119.94-120.06 Hz\). See records/2026-12-26-r162.md.
- R161 exports lock-free baldur\_power\_source\_state\(\) \(-1/0/1, external covers normal charge + 100% AC + PD bypass\) and baldur\_power\_bypass\_active\(\) \(holding/limited\) from BaldurBattery.cpp / BaldurBatteryClient.h to drive AC/Bypass vs Battery CPU Edge and DVFS profiles. Live TB323FU detected ext=1 bypass=1 eff=1 edge=1 automatically under PD bypass \(state=limited, fcc\_ua=100000\). See records/2026-12-26-r161.md.
- R159/R160 adds isolated front-camera three-rail voting \(L16B\_E0/L18B\_E0/L10B\_E0 with L11B\_E0 untouched\) in BaldurPowerMgr.cpp, upgrades default CPU/GPU/BW joint scheduling to cpufreq=3 / joint=3 / bw\_policy=7 / thermal=95 C, and updates HephaestusThermal.mm. Live TB323FU verified isolated camera power-up/down 6/6 with zero display/Wi-Fi/UFS interference and balanced 8-core execution under 95 C. See records/2026-12-26-r160.md.
- R158 adds L11B\_E0 voltage-write blocklist \(enable-only\) and shared-rail min\_mv protection in BaldurPowerMgr.cpp, adds read-only cmd-db/SPMI/TLMM/GCC helpers, baldur\_rpmh\_vote\_video\_rails\(\) \(mmcx.lvl/mxc.lvl/MM1\), and read-only LUN0 super/vendor\_a liblp v10 + ext4 firmware loader \(BaldurUfsSuperExt4.c\). Live TB323FU read vpu40\_2v.mbn \(2474696 B\) in 4 ms from LUN0 super and voted video rails cleanly. See records/2026-12-25-r158.md.
- R157 adds B1B\_E0 \(vreg\_bob1, 4th audio rail, mode+enable vote when mv=0\) and atomic baldur\_adsp\_boot\_state\(\) / baldur\_adsp\_set\_boot\_state\(\) in BaldurPowerMgr.cpp to supply WCD9395 MICBIAS/TX and serialize WCN/Wi-Fi behind ADSP cold-boot; live-verified on TB323FU \(rails=0xf, boot-1 ADSP 896 ms wq=0\). See records/2026-12-25-r157.md.
- R156 adapts BaldurDp.cpp pmap/page queries for VM16K and adds baldur\_dp\_external\_submit\_seq\(\) / baldur\_dp\_external\_latched\_seq\(\) in BaldurUsbDp while keeping 95/98/101 C thermal and TSENS5 ch11 DDR \(45.5-58.8 C\) policies intact; notes one unexplained asleep warm reset during check151 bench on boot 2 \(pbs=01/08, no panic log\). See records/2026-12-25-r156.md.
- R155 keeps thermal/PD policies unchanged while gating BaldurDp zero-copy present plumbing behind panelAwake\(\) and active-scanout EBUSY interlocks; awake &lt;95 C CoreMark verified thermal tier protection at &gt;=95 C. See records/2026-12-25-r155.md.
- R154 raises default CPU/GPU/DDR thermal tiers to 95/98/101 C \(clear 92/95/98 C\) and adds baldur-therm-c=&lt;55..95&gt; plus runtime RW sysctl hw.baldur\_thermal\_limit\_c, preserving 98/101 C zero-delay peak escalation and emergency walls. Device-verified on Y700: 95 -&gt; 70 -&gt; 95 switching and sustained &lt;95 C operation at cpu\_tier=0 / gpu\_tier=0 / 1200 MHz GPU cap. See records/2026-12-25-r154.md.
- R153 enables hw.baldur\_cpu\_joint\_policy=1, hw.baldur\_bw\_policy=7, and hw.baldur\_gpu\_therm\_smooth=1 by default \(boot-arg rollbacks baldur-cpu-joint=0, baldur-bw-policy=0, baldur-gpu-smooth=0\) and updates Hephaestus Thermal.app \(07f8e733\); device-verified on Y700 alongside live PD auto-bypass \(76 mA at 99% charge\) and BaldurBootResetReason publication. See records/2026-12-25-r153.md.
- R151/R152 device-verified IOResources.BaldurBootResetReason live publication \(pbs=01/08 r08=0203c444\_00010000 hlos=10/00 sdam48=00 smem403=00000080\_02800201\) and BALDUR-BATT 0-timeout SoCCP telemetry across 1,561+ transactions. See records/2026-12-25-r152.md.
- R151 adds read-only PMK8850 PON and SMEM Item 403 boot reset reason capture \(published to IOResources.BaldurBootResetReason\), SPMI v8 shared critical VRM write blocklist, PD bypass fast-restore \(&lt; -500 mA\), adapter-weak and sinks==3 handling, Hephaestus Thermal app updates, and SoCCP hot-reboot peer preservation. Passed ASan/UBSan in scripts/check-baldur-pon.py and scripts/check-baldur-r151.py plus signed app build. See records/2026-12-25-r151.md.
- R46 retains saved thermal settings and adds sampling of time clipped by the GPU limit and both thermal tiers on long fences. Hardware comparisons under equal loads remain pending.
- R44 shared USB2 and DP diagnostics read FSA4480 enable/select 0x98/0x18 before switching and 0xf8/0x18 with AUX active. R45 accepts shared scanout only with all four USB rail votes present, keeping USB2 on UTMI.
- In R42 log mode 19 of 22 successive policy windows showed at most 1 percent GPU busy alongside at least 80 percent residency at the 1200 MHz target. Separate isolated work from interaction boosts before changing the power policy.
- R43 waits for timing idle before retiring CTL1 and disables the diagnostic mirror on primary blank, power down or cancellation. Normal desktop thermal and GPU policy is unchanged.
- R42 keeps PIXEL0 and MDSS clocks on until the external timing generator stops and the configuration journal is restored. Only the isolated trial requests a local DMA2 clock hold.
- R41 applies separate HBR and HBR2 PHY tables. Each retry restores the PLL, AUX and clocks before selecting another lane count or rate. It does not change CPU or GPU thermal settings.
- In the R39 isolated DP trace a service pulse with HPD high interrupted the stream and PUSH\_IDLE timed out. R40 keeps PHY and link clocks voted during a same-route IRQ. Shutdown requests idle while timing runs, resets the controller and restores the saved clocks before releasing PHY resources. The USB host entry remains AUX-only.
- board.toml supplies cpufreq=1. The board governor reads baldur-cpufreq and initializes its mode to 2 before parsing that argument.
- The v8 SPMI owner window is per bus. Use the bus-local index to check EE0 and the global APID for the channel address. The 4be16839 panic occurred after DWC3 ready. The faulting instruction was not logged.
- On R18, pmset -g batt showed the internal battery switching between charging and discharging. R19 reported a drop from 94% to 90% on battery power. At sample 165 all 825 requests had replies with zero timeouts.
- The R35 CPU governor reported tier 2 during startup. The installed R38 thermal app rejected the older kernel without sending any temperature changes. The subsequent thermal-control changes add separate first-tier settings for CPU and GPU. The source bounds these values to 55–73 °C, defaults both to 70 °C and restores the defaults when both inputs are zero. Hephaestus Thermal saves the two thresholds in a one-shot LaunchDaemon and removes it on reset. On R38 the default readback was 70/70. The CLI set 68/69. After a second boot the job had completed once with status 0 and the kernel returned 68/69. Reset returned 70/70 and removed the job file. The GPU policy was using CPU temperature. Independent GPU sensing remains unverified.

### Completion criteria {#power-completion}

- Confirm regulator requests and CPU frequency changes, validate battery units and charger state, and record each supported sleep transition.

### Current limits {#power-limits}

- AC-powered SS3 timed wake is verified with platform-sleep=1 and PSCI 0x0200c354 on the trial kernel. Battery-only sleep, battery calibration, charge limits and sustained thermal behavior need independent testing. The screen button controls display blanking.

### Next action {#power-next_action}

- Verify wake sources, clock compensation and device recovery on battery power.
- Compare battery readings with an independent measurement during charging and discharge. Verify thermal settings, readback and reset on a matching kernel. Log sensor values, governor tiers and clock requests under idle and load.

### Evidence {#power-evidence}

- `source`: [Starts platform IPC and schedules CPU frequency control.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurPlatformIpc/BaldurPowerMgr.cpp)
- `source`: [Publishes battery capacity, voltage, current and charger state through IOPMPowerSource.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurUsbDp/BaldurBattery.cpp)
- `source`: [Parses the board governor mode and accesses SCMI performance domains.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurPlatformIpc/BaldurScmiCpufreq.cpp)
- `source`: [Defines the first-tier setting range and the fixed upper CPU governor thresholds.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurPlatformIpc/BaldurScmiCpufreqProto.h)
- `source`: [Publishes the thermal control version and reports CPU and GPU sensor and governor values.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurDpuDisplay/BaldurAw99706Backlight.cpp)
- `source`: [Checks the service version and compares returned settings with the requested values.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/HephaestusThermal.mm)
- `source`: [Builds the arm64 AppKit client and verifies its ad hoc signature.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/build-hephaestus-thermal.sh)
- `source`: [SPMI v8 matches 13-bit PPIDs and checks a single bus-local owner before writing.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurPlatformIpc/BaldurPowerMgr.cpp)
- `source`: [Direct PMIH0108 access is opt-in and stops on the first transaction failure.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurUsbDp/BaldurUsb.cpp)

## usb {#usb}

`implemented`

### Hardware and dependencies {#usb-inputs}

- DWC3 at 0x0a600000, SPI 133, SMMU SID 0x40, GPIO 30 USB 2.0 port mux, dual FSA4480 switches and PMIC UCSI.

### Configuration {#usb-configuration}

- R38 development entry 1 uses usb=2 baldur-usb-cdc=0 and omits dp to share the USB 2 host with port 0 AUX. An explicit dp=0 keeps USB only. Only the isolated log entry \(dp=2 tb-tpg=1 with no host\) requests a 1080p pattern.
- Both profiles include early USB CDC. macOS 27.3 \(26C5035r\) also selects BaldurUsbDp with usb=1 and dp=3.
- For continuous CDC use baldur-usb-cdc=2 usb=0 dp=0 and check the inherited USB port selection. Use a separate entry with baldur-usb-cdc=0 usb=1 for a dock or mouse.
- For an explicit CDC route on macOS add cdc-port=1 for the side connector or cdc-port=0 for the bottom connector. The board enables clocks and selects GPIO 30 after early log capture starts.

### Procedure {#usb-procedure}

- Move one dock from the short edge to the long edge and back. Check UCSI routing, xHCI enumeration and keyboard and mouse input after each move. On port 0, connect a display directly and via a USB-C dock. Inspect BaldurDPState, BaldurDPGeneration and BaldurDPBaseEDID. Unplug only HDMI and verify stale EDID removal and uninterrupted USB HID device IDs.

### Development findings {#usb-findings}

- R175u \(records/2026-12-27-r175u.md\) On two empty RxDetect ports with the panel off, secondary polls per primary interrupt fell from 3 to 2. No secondary events were delivered. Rare slow reads did not recur during the two traces. Peripheral latency remains untested.
- R175s \(records/2026-12-27-r175s.md\) xHCI remained running across four timed sleeps with no external USB devices. The IMAN and MFINDEX read latency investigation remains open.
- R175m \(records/2026-12-27-r175m.md\) R175l idle reset left a damaged timeout record at the xHCI MFINDEX address. A dedicated 1200 us read diagnostic threshold covers this 4 B word alongside the previous three IMAN words. Write policy unchanged. Underlying latency still open.
- R175l \(records/2026-12-27-r175l.md\) R175j idle reboot evidence points to a timed out xHCI IMAN0 read. RTSOFF was 4096. A 1200 us XNU read diagnostic override covers only the three four-byte IMAN words on this layout. The driver reports mask 7. The latency source remains open.
- R175c \(records/2026-12-27-r175c.md\) A separate idle reboot after R175b left an I/O read timeout at 0x0a601020, the xHCI runtime IMAN0 address. Trace this separately from the CDSP close stress tests.
- R173 guards walkHostTreePower\(\) in BaldurUsb.cpp against baldur\_system\_is\_sleeping\(\) so USB host tree walks cannot race platform sleep transitions, deployed live on TB323FU R173k. See records/2026-12-27-r173.md.
- R164 hardens BaldurDpDsc.h \(DP 1.4a DSC v1.2 capability validation &amp; bounds, verified by check-baldur-dp.py --sanitize\). See records/2026-12-26-r164.md.
- R163 silences the 2.5 s idle USB mux=0&lt;-&gt;1 polling storm in BaldurUsb.cpp and adds unconditional lock-free panic console tail capture in baldur\_usb\_cdc.c. Live TB323FU confirmed idle USB remains steady at mux=0 with zero 2.5 s flapping. See records/2026-12-26-r163.md.
- R159 adds BaldurDpDsc.h \(DP 1.4a DSC v1.2/FEC capability structs and parsing\) and refines BaldurDp.cpp / BaldurDpTrain.inc / BaldurDpFrames.inc / BaldurDpPattern.inc alongside opt-in tb-zc-relbuf-split; live PG27UCDM 4K120 mode=2 zero-copy passed with flush=453 us / copy=126 us / over=0 / phase=120/120. R160g was verified with external DP unplugged \(BaldurDPHPD=No\); dual-4K120 + 4-layer coexistence awaits monitor reconnect. See records/2026-12-26-r159.md and records/2026-12-26-r160.md.
- R158 fixes DP D3 wake/restore, adds 3x DPCD 0x2200 retry, enables direct 4K120&lt;-&gt;4K60 online switching \(directRequest=11, no 1 s checkerboard, no 4K60 rollback\), logs full 16-byte DPCD 0x060..0x06F DSC caps, adds 50 ms standby worker drain, and adds 2-thread dc cvac + slot\_ready + latch-before-queued zero-copy ordering. Live PG27UCDM verified repeated direct 4K120&lt;-&gt;4K60 switches \(20.52 ms, 25 modes, 0 rollback\), 16-byte DSC v1.2 caps \(05 21 00 04 2b 04 09 00 80 0f 0e 11 08 00 21 08\) + FEC \(ff,01\), macOS system mirror + restore, and user-confirmed flicker-free mode=2 zero-copy. See records/2026-12-25-r158.md.
- R156 updates BaldurDp.cpp, BaldurDpTrain.inc, and BaldurUsbDp.h for VM16K pmap\_valid\_page/cache checks and monotonic external frame latch sequence publication \(baldur\_dp\_external\_submit\_seq / baldur\_dp\_external\_latched\_seq\); live-verified on PG27UCDM 4K120 across 6775 mode=2 zero-copy flips \(latch\_us -75%, 0 faults, 0 underruns; live tablet kept on flicker-free mode=1 pending R157 lower-half flash fix\). See records/2026-12-25-r156.md.
- R155 adds external DP zero-copy present plumbing in BaldurDp.cpp and BaldurDpTrain.inc gated by hw.baldur\_dpu\_ext\_smmu=2 with seamless static-slot fallback; live-verified on PG27UCDM 4K120 across 7835 mode=1 + 5160 mode=2 flips with dp\_under=0 and EBUSY 2-&gt;0 interlock. See records/2026-12-25-r155.md.
- R153 updates BaldurDpTrain.inc runDesktop\(\) with two-phase modeset publish/rollback protection and post-flip routine AUX health checks \(keeping urgent HPD/miss checks pre-flip\); device-verified on PG27UCDM 4K120 \(21.28 ms handoff, 13,657+ latches, dp\_under=0, late\_check=0\). See records/2026-12-25-r153.md.
- R152 fixes the R151 SM8850 DP\_AUX\_TRANS\_CTRL GO-bit poll stall \(bit 9 does not self-clear in hardware\), cutting PG27UCDM LTTPR AUX read from 530 ms to 0.86 ms \(616x faster\) and locking 4K120 HBR3x4 handoff in 21.86 ms with 0 underruns across 36,478+ latches. R151 also verified read-only PG27UCDM DSC/FEC/LTTPR diagnostics \(no LTTPR, dsc60=05,21, fec90=ff\). See records/2026-12-25-r152.md.
- R151 adds gUsbDpPhyLock and atomic gUsbPhyTransition zero-MMIO guards across pollSecondary and computePollDelayMs, SoCCP/USB cold-boot stagger \(rollback baldur-usb-stagger=0\), idempotent setUtmiPipeLocked, AUX ACK/NACK/DEFER 7x400 us retry, D0+30 ms read-only DSC/FEC/LTTPR diagnostics, opt-in dp-sleep-d3=1, adaptive secondary USB polling \(rollback usb-poll-ms=4\), and side-port FSA4480 @0x42 init under usb=2. Passed 14/14 ASan/UBSan check-baldur-dp.py and deployed on Y700. See records/2026-12-25-r151.md.
- R47 preserves live devices, enabled ports and active resets. With two candidates on an empty route it prefers the side dock. A stale host hint no longer suppresses polling every 2.5 seconds.
- R47 PG27UCDM EDID and five USB devices on a simultaneous boot. The keyboard and mouse worked during 1440p60 desktop mirroring. USB IDs stayed unchanged through two display HPD cycles.
- R46 left an empty long-edge DP connector selected with no USB devices. Attaching the side dock first restored the keyboard and mouse. The same five USB registry IDs and six HID interfaces remained after adding the display.
- R46 keeps USB2 ownership throughout the shared test. A mode request starts a fresh probe, and a new plug selects 1080p60. No USB role swap is required for the R45 short-edge dock.
- A docked mouse produced no pointer response on either USB-C port in local image b1051d1ff14ed438. Image 4be16839ccac55da logged DWC3 ready before a panic. Both identifiers are boot image SHA-256 prefixes.
- R45 retained the same five short-edge USB device registry IDs and six HID interfaces through an unlocked 1080p60 desktop mirror on the long-edge PG27UCDM. The hub HDMI output remains untested for desktop scanout.
- R44 verbose boot enumerated 5 devices and 6 HID interfaces on the short edge before a PG27UCDM plug on the long edge. All USB registry IDs matched before and after the visible pattern. FEC returned 0xff in both read lengths before and after the D0 request.
- R43 observed 25 modes including 3840x2160 at 240 Hz via DisplayID on the USB-C input. DSC support bits were 0x05. FEC returned 0xff and is unconfirmed. R44 compares two read lengths, retries when awake, and restricts the shared usb=2 dp=2 tb-tpg=2 test to two HBR2 lanes. The normal host entry without tb-tpg remains probe only.
- R42 PG27UCDM was locked for all 18 DPCD samples during the isolated test. R43 can read up to four EDID blocks including CTA and DisplayID, extended DPCD capability at 0x2200, DSC and FEC. Signal bandwidth estimates are not a list of modes tested on the transmitter.
- R41 PG27UCDM on the long port also displayed 1080p60 after switching to HBR2 x2. Nine of nine samples were locked across 30 seconds. HBR2 x4 stopped at TPS4 with 77/11 and HBR x4 at TPS1 with 11/00.
- R41 PD2706 on the long port displayed the 1080p60 checkerboard at HBR2 x2 after HBR2 x4 lost sync and HBR x4 failed training. Nine of nine sink checks over 30 seconds were locked, including across a service IRQ. R42 tries HBR2 x2 first and does not expand a two-lane dock to four lanes.
- R40 PG27UCDM at HBR2 x4 reached 11/10 in TPS1 on three tries across both orientations. PD2706 initially passed TPS1 and TPS3 in both orientations. The first sink sample was 77/77 with RX 01, followed by three loss-of-lock samples. Only the subsequent retry reached 11/00. Both idle handshakes completed. No visible pattern. R41 adds HBR x4 and HBR2 x2 fallback on a four-lane port. A dock stays on two lanes and all profiles require a confirmed 1080p60 timing.
- R39 sustained the same five USB IDs through an HDMI replug. A separate direct DP test completed TPS1 and TPS3 and reached VIDEO\_READY. A service IRQ at high HPD immediately invalidated its own stream. A subsequent PG27UCDM plug stopped at TPS1. R40 separates service IRQ from hotplug, samples DPCD lock, and resets the controller during teardown. Both x2 and x4 require a confirmed 1080p60 mode in the isolated test.
- R38 compiles with a shared USB 2 and AUX worker. The host-ready flag, UTMI clock and rail checks guard the AUX transaction. Monitor detection depends on HPD on port 0 and distinct UCSI/PAN notices. An HDMI HPD drop clears the EDID without stopping the USB host. On R38 with usb=2, the long-edge PD2706 reported mux 2 pin C, four HBR2 lanes, EDID 3840x2160 at 60 Hz and a USB 2 hub. Unplugging cleared the EDID, changed generation 2 to 3 and set HPD low. This only verifies detection. R39 detected a two-lane HDMI bridge and the HC-L200A display \(1440x900 at 60 Hz, checksum valid\) while the two wireless input receivers remained usable. HPD falling removed the display record but left the same five USB device IDs.
- The usb argument controls the USB worker independently of early CDC and DisplayPort startup.
- The Windows receiver saw 05c6:9008 in download mode. R2 and R3 desktop boots using the inherited route did not enumerate as 1209:323f. Check the explicit port modes separately.
- The 4be16839 menu disabled CDC in every entry. With CDC=1 the host worker would otherwise quiesce the console. The device transmits buffered data only after SET\_CONTROL\_LINE\_STATE asserts DTR.
- R2 reached WindowServer and reported swap 540 in console mode. Windows detected the preceding 9008 session on the side connector, but no 1209:323f device on either connector during that boot.
- R18 entry 8 \(dp=2\) detected HPD after reconnecting the long-edge display. AUX read DPCD revision 0x12, maximum rate 0x14 and four lanes. The valid EDID listed 3840x2160 at 60 Hz first. This probe stopped before link training and produced no image \(baldur-ssh-20261224-090356.log\).
- R19 entry 1 \(usb=2\) switched the same dock from short to long to short edge \(mux 1, 0, 1\). Each connection enumerated two hubs, five devices and six HID interfaces. The operator confirmed keyboard and mouse input on both ports \(baldur-ssh-20261224-091111.log\).

### Completion criteria {#usb-completion}

- A mouse enumerates and generates pointer events on each port. A long-edge DisplayPort sink produces an image after reconnect.

### Current limits {#usb-limits}

- R45 demonstrated one simultaneous USB2 dock and direct DP mirror. HDMI mirror, SuperSpeed throughput, repeatable handoff and the earlier panic cause remain unconfirmed.

### Next action {#usb-next_action}

- Verify DisplayPort link training and a test pattern on the long edge before attempting desktop output. Capture the fault PC and LR if the earlier panic recurs.
- Record the CDC init result, USB event count, configuration, DTR, lost bytes and the first bytes actually received on the computer.

### Evidence {#usb-evidence}

- `source`: [Controls DWC3 roles and provides a separate clock and GPIO 30 setup path for dedicated CDC without starting the host worker.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurUsbDp/BaldurUsb.cpp)
- `source`: [Implements DisplayPort startup and link handling.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurUsbDp/BaldurDp.cpp)
- `source`: [Buffers early output, reports enumeration state on the console and polls during the final panic drain.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurUsbCdc/baldur_usb_cdc.c)
- `source`: [Exposes a single CDC ACM function, arms the control data stage after SETUP and waits for DTR before bulk output.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurUsbCdc/Dwc3.c)

## camera {#camera}

`implemented`

### Hardware and dependencies {#camera-inputs}

- Rear S5KJNS on CCI0 and CSIPHY3, front GC08A8 on CCI2 and CSIPHY2, sensor reset lines and 19.2 MHz master clocks.

### Configuration {#camera-configuration}

- macOS 27.3 \(26C5035r\) includes BaldurCamera but R151 removes cam=1 from board.toml defaults and gates unverified CCI writes behind cam-unsafe-cci=1. The default iPadOS 27 profile omits this archive.

### Procedure {#camera-procedure}

- Read both sensor IDs over CCI, check changing RAW10 frames on each CAMSS path, then test YUY2 capture through virtual UVC.

### Development findings {#camera-findings}

- R177p \(records/2026-12-28-r177p.md\) 睡后前后摄内部彩条各 64 帧，前摄 30.266、后摄 30.063 帧/秒。
- R177o1 \(records/2026-12-28-r177o1.md\) 唤醒后前后摄内部彩条各 64 帧，前摄 30.251、后摄 30.069 帧/秒。
- R177n \(records/2026-12-28-r177n.md\) 唤醒后前后摄内部彩条各 64 帧，前摄 30.269、后摄 30.059 帧/秒。
- R177m \(records/2026-12-28-r177m.md\) 唤醒后前后摄内部彩条各 64 帧，前摄 30.260、后摄 30.060 帧/秒。
- R177l \(records/2026-12-28-r177l.md\) 后摄和前摄内部彩条各 64 帧，分别 30.065、30.263 帧/秒。未测实景。
- R177k \(records/2026-12-28-r177k.md\) 后摄与前摄内部彩条各 64 帧，分别 30.056、30.256 帧/秒。实景未测。
- R177j \(records/2026-12-28-r177j.md\) 后摄与前摄内部彩条各 64 帧，分别 30.057、30.270 帧/秒。实景未测。
- R177i \(records/2026-12-28-r177i.md\) 睡后前后摄内部彩条各 64 帧，后摄 30.061、前摄 30.270 帧/秒，未测实景。
- R177h2 \(records/2026-12-28-r177h2.md\) 唤醒后后摄、前摄各 64 帧内部彩条，分别为 30.066、30.253 帧/秒。未测实景。
- R177g \(records/2026-12-28-r177g.md\) 唤醒后后摄和前摄各 64 帧内部彩条，30.068 和 30.257 帧/秒。实景未测。
- R177f \(records/2026-12-28-r177f.md\) 休眠后前摄和后摄内部彩条各 64 帧，30.254 和 30.056 帧/秒。未测实景。
- R177e \(records/2026-12-28-r177e.md\) 唤醒后后摄与前摄内部彩条各 64 帧，30.063 和 30.270 帧/秒。实景未测。
- R177d \(records/2026-12-28-r177d.md\) 休眠后后摄和前摄各 64 帧内部彩条，30.069 与 30.254 帧/秒，未测实景。
- R177b \(records/2026-12-28-r177b.md\) 七轮休眠后前后摄内部彩条各 64 帧，30.249 与 30.063 帧/秒。
- R177a \(records/2026-12-28-r177a.md\) 三轮后前后摄内部彩条各 64 帧，前摄 30.248、后摄 30.068 帧/秒。
- R177 \(records/2026-12-28-r177.md\) 60 秒 SS3 后前后摄内部彩条各 64 帧，前摄 30.264、后摄 30.064 帧/秒。
- R176z \(records/2026-12-28-r176z.md\) SS3 后前摄和后摄内部彩条各 64 帧，分别为 30.257 和 30.060 帧/秒。另一次前摄 64 帧为 30.271 帧/秒。
- R176y \(records/2026-12-28-r176y.md\) 唤醒后两路彩条各 64 帧，后摄 30.064、前摄 30.261 帧/秒。
- R176x \(records/2026-12-28-r176x.md\) SS3 唤醒后两路内部彩条各 64 帧，后摄 30.063 帧/秒、前摄 30.257 帧/秒。未测实景。
- R176w1 \(records/2026-12-28-r176w1.md\) SS3 后 S5KJNS 和 GC08A8 内部彩条各 64 帧，分别为 30.061 与 30.262 帧/秒。
- R176v2 \(records/2026-12-28-r176v2.md\) S5KJNS 两种复位 ID 均可识别。后摄 4080×3072 RAW10 经 PHY3 转 640×480 YUY2，10 组 1734 帧合计 30.060 帧/秒，单次最长 900 帧。前摄 7 组 738 帧合计 30.260 帧/秒。均为内部彩条，未接入 AVFoundation。
- R176u1 \(records/2026-12-28-r176u1.md\) SS3 后前摄 GC08A8 彩条 64 帧经 CoreMedia 通过，30.272 fps。
- R176t \(records/2026-12-27-r176t.md\) SS3 唤醒后 GC08A8 测试图通过 64 帧 CoreMedia，30.264 fps。
- R176r \(records/2026-12-27-r176r.md\) 唤醒后 GC08A8 内置彩条 64 帧 30.248 帧/秒，实景未测。
- R176q1 \(records/2026-12-27-r176q1.md\) 前摄内置彩条 64 帧 30.273 帧/秒，未测实景。
- R176p1 \(records/2026-12-27-r176p1.md\) 前摄传感器内置彩条 64 帧经 Core Media 交付，30.260 帧/秒。
- R176o \(records/2026-12-27-r176o.md\) 前摄 64 帧内置彩条经 Core Media 交付，30.250 帧/秒。
- R176n \(records/2026-12-27-r176n.md\) 前摄内置彩条经 Core Media 交付 64 帧，30.252 帧/秒。
- R176k1 \(records/2026-12-27-r176k1.md\) 前摄 GC08A8 内置彩条经 Core Media 交付 64 帧，30.252 帧/秒。
- R176j \(records/2026-12-27-r176j.md\) 唤醒后 GC08A8 内置彩条 64 帧交付 Core Media，30.265 帧/秒，held=0。
- R176i \(records/2026-12-27-r176i.md\) 7 组内置彩条 2507 帧共 1540300800 B，单次最多 900 帧，合计 30.262 帧/秒。第 6 帧触发阻塞收尾后立即重开 33 帧通过。
- R176h \(records/2026-12-27-r176h.md\) 16 组共 512 帧内置彩条经 Core Video 进入 Core Media，逐行核对 314572800 B，496 个完成间隔折算 30.253 fps。未测实景或系统相机。
- R176g \(records/2026-12-27-r176g.md\) SS3 后息屏两次共 64 帧内置彩条转 YUY2，未取实景。
- R176f \(records/2026-12-27-r176f.md\) 熄屏两组传感器彩条共 64 帧转 YUY2 成功，实景和应用取流未测。
- R176c1 \(records/2026-12-27-r176c1.md\) 预先应答 CSID，完成行标记和转换后才重新排队。768 帧内置彩条连续输出 640×480 YUY2，组内 30.245 帧/秒，逐字节对照和各组末帧 NV12 对照均无差异。实景和相机应用尚未验收。
- R176b \(records/2026-12-27-r176b.md\) GC08A8 的红、绿、蓝和彩条在亮屏、熄屏和 SS3 后共取 384 帧，确认 RGGB。每组一帧 YUY2 与 NV12 交叉验证，全部相符。
- R176a1 \(records/2026-12-27-r176a1.md\) 前摄 GC08A8 经 PHY2、CSID\_LITE1、VFE\_LITE1 和 RDI0 连续取流。14 组 32 帧，首中末行每次均覆盖标记。每组对一个 640×480 YUY2 帧执行 NV12 亮度和同源色度对照。累计 448 帧，取流平均 30.263 帧/秒。
- R175y \(records/2026-12-27-r175y.md\) CSIPHY2 to CSID\_LITE1 and VFE\_LITE1 RDI0 delivered 3264x2448 MIPI RAW10. First, middle and last rows changed in all 14 trials. Eight Bayer cell averages were 510/765/1020/255/255/510/765/1020. This does not validate live camera output.
- R175w \(records/2026-12-27-r175w.md\) In mode 4 PLL0 locked at e0000005 and returned to 100. In mode 5 the actual PHY2, CSID\_LITE1 and VFE\_LITE1 revisions were 40010000, 3000000a and 20070000. Six on-screen and six screen-off tests returned reset=1 with the GC08A8 in 3264x2448 standby. No RDI image data captured.
- R175v \(records/2026-12-27-r175v.md\) GC08A8 at CCI2 M1 0x31 returned ID 0x08a8 at 100 and 400 kHz. Reordered the 265 common and 173 mode writes. Six tests with the display on and six off each completed 444 writes and verified 3264x2448, four lanes, VTS 2548, stream=0. No DMA or image acquisition yet.
- R164 applies R08 clock-branch and probe hardening in BaldurCamClock.c and BaldurCamss.cpp and re-verified front GC08A8 ID read \(id=0x08a8\) live on TB323FU. See records/2026-12-26-r164.md.
- R163 hardens BaldurCamss.cpp register/probe lifecycle guards and re-verified front GC08A8 ID read live on TB323FU \(hw.baldur\_cam\_probe=2 -&gt; step=ok ok=1 id=0x08a8 cci\_rc=0x0 clk\_rc=0 mm\_rc=0 iso\_rc=0\). See records/2026-12-26-r163.md.
- R159/R160 implements BaldurCamClock.&\#123;h,c&\#125; and isolated three-rail \(L16B\_E0/L18B\_E0/L10B\_E0, L11B\_E0 untouched\) TITAN\_TOP\_GDSC + BI\_TCXO CCI2 Master 1 front-camera probe \(hw.baldur\_cam\_probe=1\|2, hw.baldur\_cam\_status\). After curing R159a/b CAMCC clock-branch/GDSC ordering in R160a, live TB323FU R160g passed 6/6 consecutive probes \(1x 100 kHz + 5x 400 kHz\): phase1=front step=ok ok=1 id=0x08a8\(want=0x08a8\) hw\_ver=0x100a0000 cci\_rst=1 cci\_rc=0x0 clk\_rc=0 own=0x3c0 mm\_rc=0 iso\_rc=0 with zero interference to display, Wi-Fi, or UFS. See records/2026-12-26-r159.md and records/2026-12-26-r160.md.
- R158 fixes PMK8850 GPIO1/8 PPIDs \(0x0B8/0x0BF\), removes duplicate DIV\_CLK1, and adds strictly zero-write Phase-0 census \(sysctl hw.baldur\_cam\_phase0\). Live TB323FU confirmed all 4 PMIC GPIOs \(0x0B8/0x0BF/0x892/0x893\) are EE0-owned valid GPIO peripherals \(t10.12\) and resolved all 9 cmd-db addresses \(L10B/L18B/L16B/L11B/L7B/L6B/C5A/mmcx.lvl=0x30080/mxc.lvl=0x300a0\) with zero hardware writes. See records/2026-12-25-r158.md.
- R151 removes cam=1 from default macOS boot arguments and gates unverified CCI writes behind cam-unsafe-cci=1 to isolate silent-reboot suspects while keeping BaldurCamera compiled. Host-compiled only; not yet deployed or device-verified. See records/2026-12-25-r151.md.
- The RAW10 conversion selects GRBG for the rear sensor and RGGB for the front sensor. Each stream needs its own color check.

### Completion criteria {#camera-completion}

- Both cameras deliver changing frames with correct colors and can restart after closing the capture application.

### Current limits {#camera-limits}

- GC08A8 internal colour bars reached Core Media in single runs of up to 900 frames. Live scenes, AVFoundation registration and rear S5KJNS identification remain unverified.

### Next action {#camera-next_action}

- Connect the front sensor to system capture with visible errors on a failed frame. Check shutdown on client exit. Verify rear S5KJNS ID 0x38ee on its separate rails.

### Evidence {#camera-evidence}

- `source`: [Handles sensor startup and RAW10 to YUY2 conversion.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurCamera/BaldurCamss.cpp)
- `source`: [Defines the virtual UVC interface for macOS.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurCamera/BaldurVirtualUvc.cpp)

## video {#video}

`implemented`

### Hardware and dependencies {#video-inputs}

- SM8850P \(Kaanapali\) Qualcomm Iris VPU 4.0 \(0x0AA00000, VIDEO\_CC 0x0AAF0000, GIC SPI 174 / INTID 206, Apps-SMMU SIDs 0x1940/0x1943/0x1944/0x1A20, PAS ID 9, video\_mem carveout 0x9A600000..0x9AE00000, stock vendor\_a:/firmware/vpu40\_2v.mbn\).

### Configuration {#video-configuration}

- macOS 27.3 \(26C5035r\) builds and force-loads libBaldurVideo.a and starting with R166 auto-enables Iris VPU 4.0 and kern.vt\_paravirt=2 at boot before userspace \(opt-out boot-args baldur-video=0 and vt-paravirt=0\); root-only sysctl hw.baldur\_video\_probe=2 runs a serialized warm decode self-test when no live VT/media sessions are active.

### Procedure {#video-procedure}

- Verify boot-time kern.vt\_paravirt=2 and sysctl hw.baldur\_video\_status / IOResources.BaldurVideoStatus, run video-probe across H.264/HEVC-8/HEVC-10 streams, and confirm concurrent hw.baldur\_video\_probe=2 returns EBUSY while active and READY+DEC\_EXACT while idle.
- For AV1, follow records/2026-12-27-r176l.md. Compare all visible rows of both planes with the independent reference. Check PTS, hardware status, errors, drops, decoder session changes and release.

### Development findings {#video-findings}

- R177p \(records/2026-12-28-r177p.md\) 混合负载 4K AV1 交付 360/360 帧，29.835 帧/秒。8 位与 10 位息屏 535/535、亮屏 533/533，48 次定位与 24 次取消通过。
- R177o1 \(records/2026-12-28-r177o1.md\) 混合负载 4K AV1 交付 360/360 帧，29.843 帧/秒。8 位及 10 位息屏 535/535、亮屏 533/533，定位 48 次、取消 24 次通过。
- R177n \(records/2026-12-28-r177n.md\) 混合负载 4K AV1 交付 360/360 帧，29.842 帧/秒。8 位及 10 位息屏 534/534、亮屏 532/532，定位 48 次、取消 24 次通过。
- R177m \(records/2026-12-28-r177m.md\) 混合负载 4K AV1 交付 360/360 帧，29.842 帧/秒。8 位及 10 位息屏 534/534、亮屏 532/532，定位 48 次、取消 24 次通过。
- R177l \(records/2026-12-28-r177l.md\) 并发 AV1 360/360，29.842 帧/秒。睡后息屏和亮屏各 532/532，48 次定位、24 次取消通过。
- R177k \(records/2026-12-28-r177k.md\) 并发 AV1 360/360，29.840 帧/秒。睡后息屏与亮屏各 533/533，定位 48 次与取消 24 次通过。
- R177j \(records/2026-12-28-r177j.md\) 混合负载 AV1 360/360，29.834 帧/秒。睡后息屏 533/533、亮屏 532/532，定位 48 次与取消 24 次通过。
- R177i \(records/2026-12-28-r177i.md\) 解锁前台 10 位 AV1 四次交付 1444/1444 帧，混合负载交付 360/360 帧。睡后四次息屏与亮屏交付 1066/1066 帧，48 次定位与 24 次取消通过。
- R177h2 \(records/2026-12-28-r177h2.md\) 采集队列启动后为等待中的 AV1 首帧完成请求重设一次期限。六次息屏和四次亮屏交付 2664/2664 帧，120 次定位和 60 次取消通过，三轮并发 1080/1080 帧。
- R177g \(records/2026-12-28-r177g.md\) AV1 混合负载 360/360，29.850 帧/秒。息屏和亮屏各两次冷启动合计定位 48/48、取消 24/24。
- R177f \(records/2026-12-28-r177f.md\) 混合负载 360/360 帧。亮屏准备一次未在 4 秒内完成，补测后 8/10 位亮暗屏定位共 48/48、取消 24/24。
- R177e \(records/2026-12-28-r177e.md\) 息屏和亮屏四次 AV1 冷启动，定位 48/48、取消 24/24，驱动各收发 1066 帧，无错误和强制排空。
- R177d \(records/2026-12-28-r177d.md\) AV1 冷启动 24/24，另测原片 708 个非关键帧、取消 354 次均通过。应用切换两条原片同一进程，均释放解码会话。
- R177c \(records/2026-12-28-r177c.md\) 原片亮屏 708 次定位及 354 次取消均通过，8/10 位各播放 360 帧。另四次预加载超时，每次硬件排空一次，输入共 57，输出 4。
- R177b \(records/2026-12-28-r177b.md\) 混合负载下 4K AV1 P010 离屏 360/360 帧，29.844 帧/秒。
- R177a \(records/2026-12-28-r177a.md\) 混合负载下 4K AV1 P010 离屏 360/360 帧，29.817 帧/秒。
- R177 \(records/2026-12-28-r177.md\) 亮屏并发 Linux、Metal 和 4K AV1 P010 离屏播放，360/360 帧，29.839 帧/秒。
- R176z \(records/2026-12-28-r176z.md\) 两档混合负载各通过 360/360 帧 4K AV1 P010 离屏播放，分别 29.847 与 29.833 帧/秒。
- R176y \(records/2026-12-28-r176y.md\) 亮屏混合负载两档各 360/360 帧，4K AV1 P010 离屏分别 29.841 与 29.844 帧/秒。
- R176x \(records/2026-12-28-r176x.md\) 4K AV1 P010 离屏播放 360/360，29.841 帧/秒，最大间隔 96.504 毫秒。
- R176w1 \(records/2026-12-28-r176w1.md\) 4K AV1 P010 离屏 360/360，29.842 帧/秒，最大间隔 96.565 毫秒，与 Metal 和 Linux 共同运行 0.867374 秒。
- R176v2 \(records/2026-12-28-r176v2.md\) 4K AV1 P010 离屏 360/360，抽验 3 帧，29.842 帧/秒，最大间隔 96.474 ms，与 Metal 和 Linux 共同运行 0.853925 秒。
- R176u1 \(records/2026-12-28-r176u1.md\) 混合负载中 4K AV1 P010 离屏 360/360，29.844 fps，抽验 3 帧。与 Metal 和 Linux 同时运行 1.178282 s。
- R176t \(records/2026-12-27-r176t.md\) 运行 Linux 和 Metal 期间另跑 4K AV1 P010 离屏播放，观察到 360/360 帧，29.847 fps。三项同时重叠 0.992587 s。
- R176s \(records/2026-12-27-r176s.md\) 两条 4K 8/10 位 AV1 MP4 各修正 90 处 sdtp 多帧样本依赖标志，码流不变。修正副本直接定位 708/708、取消 354/354，原片仍失败。
- R176r \(records/2026-12-27-r176r.md\) 4K 8/10 位播放两轮 1440 帧，29.843–29.859 帧/秒。48 次从关键帧顺放到目标、24 次取消、另 1200 帧逐帧比对通过。直接定位第 17 帧仍失败。
- R176l \(records/2026-12-27-r176l.md\) Y700 两轮 AV1 8/10 位共 2400 帧，4K 关键帧前后跳转均复用会话，12 次 1080p 和 4K 互切均重建。逐帧 PTS、Y 和 UV CRC 正确。带校验的 360 帧跳转均超过 12 秒，实际播放节奏未测。
- R175z1 \(records/2026-12-27-r175z1.md\) 4K AV1 在 PSC 后复用 96288768 B 规格一致的工作缓冲。8 位、10 位均通过 360 和 1800 帧强制硬解，1080p 对照各 60 帧，合计 4440/4440，零丢帧和错误。
- R175u \(records/2026-12-27-r175u.md\) Iris hardware decode passed 9 x 60 frames of 1080p AV1, VP9, HEVC and AVC, followed by 60 more 10-bit AV1 frames after sleep. No drops or errors. No AV1 quirks or video driver changes.
- R173 hardens BaldurIrisPhase0.cpp SMMU/MMIO accessors \(rd32/wr32\) to explicit non-writeback ARM64 inline asm ldr/str \(W01 gate, zero writeback instructions in BaldurIrisPhase0.o\) and extends shared BaldurUfsSuperExt4.c to read-only LUN 4 dsp\_a/b ext4 partitions for CDSP shell loading, verified by check-baldur-r158.py ASan/UBSan and deployed live on TB323FU R173k. See records/2026-12-27-r173.md.
- R167 implements VideoToolbox dcap/,dca v6 capability RPC \(BaldurVtCaps.h, VtHost.cpp, BaldurIrisPhase0.cpp\) and exact Kaanapali VPU 4.0 VP9/AV1 buffer geometry, message-scoped 2-pass HFI frame\_info\(\) \(PICTURE\_NOSHOW=0x40, DATA\_CORRUPT, PSC props-before-cmd\), AV1 OBU classifier, and VP9 B.2.1 superframe scanner across BaldurIrisHfiGen2.&\#123;h,c&\#125;, BaldurIrisBufVpu4x.&\#123;h,c&\#125;, BaldurIrisSession.&\#123;h,c&\#125;, and BaldurIrisMedia.cpp. Live TB323FU verified dcap12\(ok12:f0:h6:v0:a6\) returning VTSupportedProfiles=\(1,2\) L153 for HEVC and Profile 0 L13 \(110, 08/10\) for AV1, flipping AVURLAsset isPlayableExtendedMIMEType for all hvc1.\* 0-&gt;1 \(and vp09 8/10-bit = 1 after supplemental registration, av01 8/10-bit = 1\); video-probe-r167 --require-hardware passed 300/300 frames with 0 errors and gfsr=0x0 across H.264 1080p, HEVC 8/10-bit 1080p, VP9 Profile 0 8-bit 1080p \(60/60, 0.191 s = 314 FPS\), and VP9 Profile 2 10-bit P010 1080p \(60/60\). AV1 8/10-bit hit HFI 0x4000003 \(UNSUPPORTED\_SETTING on port=1\) during open/start and is queued for R168 fix. See records/2026-12-26-r167.md.
- R166 promotes Iris VPU 4.0 + kern.vt\_paravirt=2 to default boot-time auto-enable \(opt-out baldur-video=0 / vt-paravirt=0\) with a pre-userspace readiness barrier in Macos27Services.cpp, shared Apps-SMMU CB ownership + full SMR overlap scan in BaldurIrisPhase0.cpp, zero-polling IOLockSleep idle media worker in BaldurIrisMedia.cpp, live guest-session counting + serialized warm hw.baldur\_video\_probe=2 EBUSY exclusion in VtHost.cpp / VtParavirt.cpp, and dcop miss tracing. Live TB323FU booted directly to kern.vt\_paravirt=2 / state=2 step=10 / cb=79 / gfsr=0x0 \(18 boot VT sessions auto-probed\), passed idle warm READY+DEC\_EXACT twice \(115.6/82.2 ms, y=0x164a112f/uv=0xd0fdd23e, crc=1, kern.vt\_paravirt=2 retained\), decoded 4 live video-probe sessions \(H.264 420v, HEVC-8 420v, HEVC-10 P010 x420, concurrent HEVC-8: vt=st2/s22\(live0\)/in240/out240/err0\(0:0\)/dcop0\(''\)/m4:4:240:240/me0\(0x0\)\), verified concurrent hw.baldur\_video\_probe=2 returns EBUSY without disrupting active decode, and isolated Safari HEVC rejection to VTCopyHEVCDecoderCapabilitiesDictionary omitting SupportedProfiles/PerProfileSupport \(while AVURLAsset av01.0.08M.08 / 09M.08 = 1\). See records/2026-12-26-r166.md.
- R164 achieves first live macOS 27.3 VideoToolbox zero-copy multi-session hardware decode on SM8850P Qualcomm Iris VPU 4.0 \(inner UUID 30ADEF77-07ED-327E-95E2-58870675E572, VM16K\): adds IrisMedia.h, BaldurIrisDevice.h, BaldurIrisMedia.cpp, VtWire.h, VtHost.cpp, and VtParavirt.cpp bridging kern.vt\_paravirt to HFI Gen2; fixes Kaanapali VPU 4.0 HEVC PERSIST \(737280 B\) / H.264 PERSIST \(811008 B\) / HEVC LINE floor / VP9 &amp; AV1 PERSIST sizing, restores mainline H265D\_MAX\_SLICE=3601U in BaldurIrisBufVpu4x.c \(eliminating 740 KiB HEVC NON\_COMV under-allocation\), aligns codec dimensions \(16 H.264 / 32 HEVC-VP9-AV1, e.g. 1920x1088 bottom=8\) + dpbCount&gt;=4U in BaldurIrisMedia.cpp, and adds live me/de HFI telemetry. Live TB323FU video-probe --require-hardware passed 4 consecutive sessions \(240/240 frames, 0 drops, 0 errors, 0 SMMU faults\) after READY+DEC\_EXACT \(16.0 ms\) and kern.vt\_paravirt=2: H.264 1080p NV12 420v \(60/60, 1.421 s\), HEVC 8-bit 1080p NV12 420v \(60/60, 1.237 s\), HEVC 10-bit P010 1080p x420 \(60/60, 1.540 s\), and H.264 repeat \(60/60, 1.290 s\) with vt=st2/s4/in240/out240/err0\(0:0\)/m4:4:240:240/me0\(0x0\)/l785:664:0:400. See records/2026-12-26-r164.md.
- R159/R160 achieves first live bit-exact SM8850P Qualcomm Iris VPU 4.0 hardware H.264 decode on TB323FU \(inner UUID 2E91570A, VM16K, hw.baldur\_video\_probe=2\): adds BaldurIrisMmu.&\#123;h,c&\#125;, BaldurIrisBufVpu4x.&\#123;h,c&\#125;, BaldurIrisSession.&\#123;h,c&\#125;, and BaldurIrisTestBitstreams.h; aligns BaldurIrisClock.c to Kaanapali clk\_rcg2\_shared\_ops \(MVS0C/MVS0/MVS0B/MVS0A\) + gdsc\_init + CBCR\_HWCG skip, fixes WRAP\_CORE\_PWR\_STAT \(0xB0080\) and strips 14 non-VPU4 QoS writes in BaldurIrisVpu4x, adds HFI Gen2 ifpc/debug\_config/17B DBGQ parsing, raises BALDUR\_IRIS\_MAX\_OUT\_BUFS 8-&gt;24, adds PSC input internal buffer reconfiguration, and applies H.264 SPS 192x128-&gt;128x128 crop before CRC32. Live R160g passed both cold \(r=1, 71.4 ms, irq=56\) and warm \(r=2, 69.7 ms, irq=110\) sessions with note=READY+DEC\_EXACT, exact golden CRCs \(y=0x164a112f, uv=0xd0fdd23e\), exact SMPTE luma bars \(235/209/144/17\), crc=1, gfsr=0x0, cbfsr=0x400, wd=0 \(15.7 ms decode without extra debug chatter in R160f\). Passed ASan/UBSan in scripts/check-baldur-r158.py and scripts/check-baldur-r159.py. See records/2026-12-26-r159.md and records/2026-12-26-r160.md.
- R158 achieves first live SM8850P Qualcomm Iris VPU 4.0 Phase-0 bring-up on TB323FU \(UUID F5F75B8B, VM16K\): strictly read-only BaldurUfsSuperExt4.c loaded vendor\_a:/firmware/vpu40\_2v.mbn \(2474696 B\) from LUN 0 super in 4 ms; in 128 ms total, BaldurIrisPhase0 allocated free Apps-SMMU cb=76 \(coexisting conflict-free with DPU13 external SMMU cb=75\), voted mmcx.lvl/mxc.lvl/MM1, configured Taycan-EKO-T PLL0..3 + 5 GDSCs + inverted MVS0\_FREERUN\_MEM, authenticated PAS ID 9 + 2x MP\_VIDEO\_VAR \(scm=0/0x0\), booted VPU 4.0 \(efuse=0x80000800, ctrl=0x1, GIC INTID 206 irq=3 wd=0\), and completed mainline HFI Gen2 SYS\_INIT + IMAGE\_VERSION handshake \(init=1, fail=0, syserr=0, msgs=2, gfsr=0x0, note=READY, fw='14:vfw-4.0:rel0042-6703dfc79be4cfaa4375766596b3b1f2606b970f PROD :vl-hvoggu-gridsdcb'\). Passed ASan/UBSan in scripts/check-baldur-r158.py. See records/2026-12-25-r158.md.

### Completion criteria {#video-completion}

- Boot-time Iris and VideoToolbox are enabled. R164 verified H.264 and HEVC. R167 covered VP9. R175z1 verified sustained 4K AV1 decoding and R176l checked keyframe seeks and resolution switches with session recreation.

### Current limits {#video-limits}

- H.264, HEVC, VP9 and AV1 have hardware decode results on the Y700. Direct AV1 seeks in the two original MP4s still fail at frame 17. R176s corrects separate copies only. Resolution changes require session recreation.

### Next action {#video-next_action}

- Check browser playback, display pacing, additional MP4 layouts and a wider range of content.

### Evidence {#video-evidence}

- `source`: [SM8850P Iris VPU 4.0 Phase-0 bring-up, SMMU Stage-1, PAS ID 9, GIC SPI 174, and clean teardown.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurVideo/BaldurIrisPhase0.cpp)
- `source`: [Strictly read-only allowlisted Android super \(liblp v10\) + ext4 vendor firmware reader.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurPlatformIpc/BaldurUfsSuperExt4.c)

## npu {#npu}

`implemented`

### Hardware and dependencies {#npu-inputs}

- SM8850P \(Kaanapali\) Qualcomm Hexagon HTP v81 NPU \(CDSP PAS ID 37 cdsp\_dtb + PAS ID 18 cdsp, shared IPCC SPI 246, SMP2P HANDOVER, Apps-SMMU compute-cb@1 sid\_pos=56 / 34-bit DMA, GLINK fastrpcglink-apps-dsp, read-only UFS LUN 4 dsp\_b:/cdsp/fastrpc\_shell\_unsigned\_3\).
- Stock macOS 27.3 AppleNeuralEngine.framework \_ANEVirtualClient -&gt; AppleVirtIONeuralEngineDevice -&gt; /Library/UniXNU/baldur-aned -&gt; /usr/local/lib/libcdsprpc.dylib -&gt; /usr/local/lib/hexagon/libbaldur\_htp\_skel.so.

### Configuration {#npu-configuration}

- macOS 27.3 \(26C5035r\) builds and force-loads libBaldurCdsp.a alongside deferred BaldurVirtAne.late.o \(\_\_mod\_deferred only, zero \_\_mod\_init\_func\) inside libBaldurMacos27Services.a, publishing /dev/fastrpc-cdsp, hw.baldur\_cdsp\_status, AppleVirtIONeuralEngineDevice \(ver=3 board=0x90 arch=h16g/a0\), and hw.baldur\_ane\_status \(opt-out boot-args baldur-cdsp=0 / baldur-ane=0\).
- Dual-track NPU userspace preserves /usr/local/lib/libcdsprpc.dylib + reverse-listener pre-map slot r-&gt;images\[1\] for direct native LLM/ggml-hexagon/QNN execution alongside AppleNeuralEngine translation in /Library/UniXNU/baldur-aned.

### Procedure {#npu-procedure}

- Run scripts/check-baldur-r173-cdsp.py --sanitize, check\_baldur\_mil\_parser, and test\_baldur\_mil\_lowering on host; verify W01 \(zero writeback ldr/str in BaldurCdspPas.o\) and W04 \(BaldurVirtAne.late.o \_\_mod\_deferred only\).
- On TB323FU, check sysctl hw.baldur\_cdsp\_status and hw.baldur\_ane\_status, run cdsp-smoke and htp-smoke against Hexagon HTP v81, start baldur-aned, and verify baldur-ane-e2e and baldur-hvx-bench \(ran\_on\_htp=1, max\_abs\_err=0.000000\).

### Development findings {#npu-findings}

- R177p \(records/2026-12-28-r177p.md\) 保留 R175r 服务。六轮 ANE、5 秒空闲释放与独立 HTP 交替，close=13/0、maps=0、held=0、poison=0。
- R177o1 \(records/2026-12-28-r177o1.md\) 睡前后合计 6 轮 ANE、5 秒空闲释放及独立 HTP，close=13/0、maps=0、held=0、poison=0。
- R177n \(records/2026-12-28-r177n.md\) 睡前后合计 6 轮 ANE、5 秒空闲释放及独立 HTP，close=13/0、maps=0、held=0、poison=0。
- R177m \(records/2026-12-28-r177m.md\) 睡前后合计 6 轮 ANE、5 秒空闲释放及独立 HTP，close=13/0、maps=0、held=0、poison=0。
- R177l \(records/2026-12-28-r177l.md\) 六轮 ANE、空闲释放与独立 HTP 后 close=13/0、maps=0、held=0、poison=0。七轮 CDSP 内核区间休眠占比均为 100%。
- R177k \(records/2026-12-28-r177k.md\) 六轮 ANE、5 秒空闲释放和独立 HTP 后 close=13/0、maps=0、held=0、poison=0。三轮 SS3 内核区间 CDSP 全程休眠。
- R177j \(records/2026-12-28-r177j.md\) 六轮 ANE、5 秒空闲释放和独立 HTP 后 close=13/0、maps=0、held=0、poison=0。三轮 SS3 内核区间 CDSP 全程休眠。
- R177i \(records/2026-12-28-r177i.md\) 六轮 ANE、5 秒空闲释放和独立 HTP 后 close=13/0、maps=0、held=0、poison=0。三轮 SS3 内核区间 CDSP 全程休眠。
- R177h2 \(records/2026-12-28-r177h2.md\) 三轮 SS3 测得 CDSP 全区间休眠。六轮 ANE、5 秒空闲释放及独立 HTP，close=13/0、maps=0、held=0。
- R177g \(records/2026-12-28-r177g.md\) 六轮 ANE、5 秒空闲释放与八线程独立 HTP，close=13/0、maps=0。
- R177f \(records/2026-12-28-r177f.md\) 六轮 ANE、5 秒空闲释放和八线程 HTP，close=13/0、maps=0。
- R177e \(records/2026-12-28-r177e.md\) 休眠前后六轮 ANE、5 秒释放和八线程 HTP 回归，CDSP close=13/0、maps=0。
- R177d \(records/2026-12-28-r177d.md\) 六轮 ANE、5 秒空闲释放与独立八线程 HTP 回归。CDSP close=13/0，maps=0。
- R177b \(records/2026-12-28-r177b.md\) CDSP 启动前、请求后及交接后 DDR\[2\] 均为 0x21000400。六次 ANE、5 秒空闲释放和独立 HTP 通过，关闭计数 13/0。
- R177a \(records/2026-12-28-r177a.md\) 休眠前后共 6 轮 ANE 计算、5 秒空闲释放与独立八线程 HTP 通过。映射均从 3 归零，关闭计数从 1/0 到 13/0。
- R176f \(records/2026-12-27-r176f.md\) 校正旧待办，沿用 R175r 的八线程和 5 秒空闲释放。短提示独立 llama.cpp 仍慢于 CPU，本轮未重测速度。
- R175r \(records/2026-12-27-r175r.md\) The 28-layer CoreML model used 196 mapped LUT4 projections and matched the nine-token reference. Eight decode steps ran at 2.01 tok/s and sixteen at 1.92. Default MLModel won 24/24 MLP and 6/6 LM-head pairs. Separate short GGUF decode still trails CPU.
- R175q \(records/2026-12-27-r175q.md\) New method 8 streams Q4\_TILE vectors through shared input and output buffers. Four-thread ggml-hexagon tg16 averaged 17.686 tok/s versus 7.569 per-call and 12.130 on CPU. Nine tokens matched CPU, but the short decode remained slower at 13.96 versus 17.04 tok/s.
- R175p \(records/2026-12-27-r175p.md\) Claim prepared IOSurface remaps immediately on handoff. Match the native unmap notification under the relay lock on the owner thread. A 900 us gap probe completed 1248 HTP predictions. Full 3B CoreML hybrid matched the M4 Max token IDs at 1.37 tok/s.
- R175o \(records/2026-12-27-r175o.md\) HTP0 dispatches Q4\_0 projections with Q8\_0 inputs through libcdsprpc. The 28-layer model generated the same nine tokens as CPU. The queue reported 1260 batches, 1764 ops and 2729 vectors. Other operations stay on CPU.
- R175n \(records/2026-12-27-r175n.md\) Added Q4\_TILE with HVX vrmpy and FP32 accumulation. The two 3B decode runs reached 7.35 and 7.62 tok/s. All 1571 projections hit the resident store on each run. CPU remained faster. Upstream ggml-hexagon queue support is separate work.
- R175m \(records/2026-12-27-r175m.md\) Unconfigured MLModel on battery beat CPUOnly for all 120 TestMlp256 and 36 standalone LM head rounds. Median paired speedups were 2.020x and 1.543x. Logs confirmed 12480 sparse HTP replies and 864 head evaluations. A validated diagonal plus permuted projection can stay in HVX registers. General sparse fallback retained.
- R175l \(records/2026-12-27-r175l.md\) Stock CoreML reached 12/12 and 11/12 wins on the LM head, 14/16 and 16/16 on TestMlp256 for varied and fixed input. All maximum indices matched. Full hybrid inference reproduced nine M4 Max IDs with 429 HTP evaluations at 809.6 ms per step. The fast CPU cases still need work.
- R175j \(records/2026-12-27-r175j.md\) Two stock CoreML runs gave the LM head 9 and 11 wins out of 12. TestMlp256 won 3 and 0. All maximum indices matched CPUOnly. The 28-layer hybrid run reproduced nine M4 Max IDs at 743.6 ms/step.
- R175i \(records/2026-12-27-r175i.md\) Twelve varied-input comparisons each favored the CoreML LM head and the opt-in sparse session with median paired speedups 1.435x and 1.811x. Default MLModel on TestMlp256 lost all twelve. All maximum indices matched CPUOnly. The 28-layer hybrid run matched nine M4 Max IDs at 762.9 ms per decode step.
- R175h \(records/2026-12-27-r175h.md\) A bounded sparse HVX pipeline returned all 440 replies over five RPCs. The standalone LM head won eight of ten varied-input rounds. TestMlp256 remained slower than CPUOnly. A 28-layer run matched all nine M4 Max IDs at 827.2 ms per decode step.
- R175g \(records/2026-12-27-r175g.md\) The 28-layer model matched nine M4 Max IDs at 781.3 ms/step over eight decode steps. Eight direct FP16 imports halved LM head RPC count. The standalone head won two out of six paired CPU comparisons.
- R175f \(records/2026-12-27-r175f.md\) Twelve release and smoke pairs per kernel passed. The CoreML 28-layer run matched all nine reference tokens. Standalone llama.cpp produced identical output with a direct v81 Q4\_0 adapter at 0.62 versus 10.02 tok/s in the short decode benchmark.
- R175d \(records/2026-12-27-r175d.md\) All 2744 LUT4 projections in 14 steps used native HVX lookup. The same nine generated IDs matched M4 Max. Production service averaged 1059.5 ms per step, versus 6986.0 ms with R175c. Three biased linear layers and two ReLUs shared one RPC.
- R175c \(records/2026-12-27-r175c.md\) Both E5RT chunks expose 15 procedures. All 429 evaluations used HTP operations and all nine generated IDs matched M4 Max ANE. Sliced FP16 KV reads brought average decode to 6986.0 ms. Host arithmetic remains in this hybrid path.
- R175b \(records/2026-12-27-r175b.md\) The reverse listener drains before DMA retirement. Two builds passed 12 alternating ANE and direct HTP rounds each. Applying the IOSurface view offset and 64-byte row pitch returned 64205 at 1.2881 through CoreML for the 3B LM head. Full generation remains open.
- R175a exercises a real 3B LLM \(anemll-Meta-Llama-3.2-3B-ctx512\_0.1.1, 2.58 GB\) through stock macOS 27.3 CoreML.framework -&gt; baldur-aned \(0d66c1b4\) -&gt; Hexagon HTP v81 \(libbaldur\_htp\_skel.so 81e11c96\) on live R173k \(kern.uuid 69750F20-CDEF-33D3-9724-11B45BFE010F\), fixing a critical HVX-128B FP32 reduction bug in package/BaldurHTP/kernels.c:97 \(for\(int r=64; r; r&gt;&gt;=1\) rotated 32-bit floats by 2 and 1 bytes, corrupting real LLM weights to +/-65504.0; fixed to r&gt;=4 and relinked with Hexagon QuRT ELF ABI flags -z max-page-size=0x1000 --no-rosegment -z norelro -z separate-loadable-segments --hash-style=sysv\). Extends BaldurMilParser/BaldurMilLowering/baldur\_aned with compact LUT4 \(U4/I4 constexpr\_lut\_to\_dense\), multi-function/state/inline-scalar/slice\_mask/ReduceMax/Tile support, FAST DISK LOAD \(752 MiB weights1.bin in \~0.2 s\), N-tiled &lt;=48 MiB zero-copy DMA GEMM, and batched multi-head Matmul \(host ASan/UBSan check\_baldur\_mil\_parser + test\_baldur\_mil\_lowering PASS\). Live TB323FU: 3B lm\_head \(752 MiB, 8x \[16032,3072\] 1x1 Conv, 128,256 vocab\) executes 100% on Hexagon HTP v81 \(ran\_on\_htp=1, hot cache reload 186.1 ms, single HVX worker 967.94 ms vs 8-core ARM CPU 725.78 ms, OUT\[0..3\] matching FP32 truth to &lt;=0.0001-0.0002 / 1 ULP FP16, hw.baldur\_cdsp\_status ok=112 fail=0 gfsr=0x0, hw.baldur\_ane\_status sio=1581/0\); 14-layer chunk01 passes VALIDATE\(0x11\) on all 1012/1159 FP16 ops incl. 98 LUT4 projections. Isolates final 3B CoreML E2E items \(8.09 MiB E5RT output IOSurface stride/offset + multiprocedure/ane\_mil\_model multi-func dispatch\) and root-causes BaldurCdspPas.cpp session\_close initHandle UAF \(mitigated live via --idle-release 0 pending R175 kernel fix\). See records/2026-12-27-r175a.md.
- R174 completes end-to-end unmodified stock macOS 27.3 CoreML.framework \(MLComputePlan + E5RT + MLModel\) hardware offload onto SM8850P Hexagon HTP v81 silicon over the live R173k kernel \(kern.uuid 69750F20-CDEF-33D3-9724-11B45BFE010F, baldur-aned SHA 3a6446f6, ASan/UBSan check\_baldur\_mil\_parser + test\_baldur\_mil\_lowering PASS\): implements Selector 0x11 validateNetworkCreate \(2040 B binary struct -&gt; NSPropertyListBinaryFormat\_v1\_0 echoing vreq.version\), E5RT MIL tensor\_buffer/strides/milId/main\_ane/inline-const parsing + stride preservation in BaldurMilLowering, board=0x110 arch=h16g/h16c device identity, JSON modelAttributes writeback \(ANEFModelDescription + NetworkStatusList\), E5RT compiled-model cache reuse \(cmd=5/cmd=2\), zero-copy rpcmem\_alloc SMMU DMA buffers \(&gt;64 KiB up to 64 MiB\) + HTP ReLU/SiLU/GELU/Add/Mul dispatch, /Library/LaunchDaemons/com.baldur.aned.plist auto-start, and 5.0 s idle CDSP session release for seamless dual-track libcdsprpc.dylib coexistence. Live TB323FU TestMlp256.mlmodelc \(\[64,256\]-&gt;256-&gt;256-&gt;128 FP16 MLP+ReLU\): MLComputePlan chooses &lt;MLNeuralEngineComputeDevice&gt; on all 5 ops, cold compile + hot cache-hit both verify 8192/8192 outputs max\_abs\_err=0.000000 \(avg 32.678-33.177 ms vs 81.072 ms pre-DMA, 0 CPU fallbacks, ran\_on\_htp=1\); baldur-ane-e2e and baldur-hvx-bench \(8.969 ms, 8192/8192 0.000000 err\) pass; standalone htp-smoke passes before and after idle release while com.baldur.aned remains active and seamlessly re-acquires HTP on the next CoreML eval \(hw.baldur\_cdsp\_status ok=260 fail=0 gfsr=0x0; hw.baldur\_ane\_status sio=5990/0\). See records/2026-12-27-r174.md.
- R173 \(R173f -&gt; R173h -&gt; R173i -&gt; R173j -&gt; R173k\) achieves full-stack live hardware execution on SM8850P Hexagon HTP v81 NPU and stock macOS 27.3 AppleNeuralEngine.framework translation on TB323FU \(runtime kern.uuid 69750F20-CDEF-33D3-9724-11B45BFE010F, boot-r173k.img SHA 30a0e389, VM16K\): cold-boots PAS 37 + PAS 18 over shared IPCC SPI 246 \(hub=148/0/0\) + Apps-SMMU bank=74 \(gfsr=0x0, cbfsr=0x400\), auto-loads dsp\_b:/cdsp/fastrpc\_shell\_unsigned\_3 \(1,458,020 B\) in \~4 ms, boots unsigned UserPD via mainline FASTRPC\_SCALARS\(7, 4, 0\) + 24 B inbuf\[6\] + 1 MiB-aligned 8 MiB initmem \(XN=0\) in 20 ms, separates reverse-listener QuRT thread tid=clientId+0x10000, aligns HLOS AEEStdErr \(AEE\_EOFFSET=0\), and pre-maps freestanding Hexagon v81 ELF libbaldur\_htp\_skel.so \(SHA 5d7f147f, zero DT\_NEEDED\) via FASTRPC\_MAP\_FD \(flags=2\) served zero-copy through apps\_std sub=36 in 0.38 ms.
- Live TB323FU R173k hardware evidence: cdsp-smoke \(e6c1773d\) verified INIT\_ATTACH rv=0, arch=0x8081 hvx128=8 vtcmPage=8388608, 4 MiB SMMU DMA rw\_ok=1; htp-smoke \(0b07f0bf\) verified ABI=1 arch=81 HVX=128 workers=1 max\_ops=64 and xor\_smoke PASS 64B \(rc=0x0\); baldur-aned \(615f7345\) reported Hexagon HTP v81 LIVE + AppleVirtIONeuralEngineDevice ver=3 board=0x90 arch=h16g/a0 htp\_live=1; baldur-ane-e2e \(79bc64cd\) ran stock AppleNeuralEngine.framework 4x4 FP16 MIL Linear end-to-end \(compile/load/evaluate/unload ok=1, y=\[3,5,7,9\], ran\_on\_htp=1\); baldur-hvx-bench \(7d259511\) ran \[64x128\]x\[128x128\] FP16 MIL Linear on real 128-byte HVX SIMD \(Q6\_Wqf32\_vmpy\_VhfVhf\) verifying 8192/8192 outputs with max\_abs\_err=0.000000 and avg\_latency=9.717 ms across 11/11 runs \(ran\_on\_htp=1, sio=134/0\). Post-R173k kernel fix in BaldurVirtAne.cpp::writeStructOutput \(setting structureOutputDescriptorSize for &gt;4 KiB OOL replies\) compile-verified in full VM16K kernel \(kernel.macho SHA f07f260e, W01/W04 GREEN\), while live baldur-aned enforces 4 KiB chunks. Stock CoreML.framework MLModel smoke passes \(\[3,5,7,9\]\) with clean fallback pending Selector 0x11 \(validateNetworkCreate\) in R174. See records/2026-12-27-r173.md.

### Completion criteria {#npu-completion}

- Verify CDSP boot, FastRPC, a v81 HVX worker pool, correct outputs from default MLModel and standalone llama.cpp, and release between clients. Record setup and decode separately.

### Current limits {#npu-limits}

- R175r uses eight HVX workers and verified 28-layer mixed Core ML decoding. Default TestMlp256 won 24/24 paired runs and the LM head won 6/6. The standalone llama.cpp hybrid path still lost short decode at 16.46 versus 23.89 tok/s on CPU. The CDSP listener uses a single client with 5 s idle release.

### Next action {#npu-next_action}

- Profile remaining DSP weight traffic and RPC overhead on longer prompts. Retain token equality and report preparation separately.

### Evidence {#npu-evidence}

- `source`: [SM8850P CDSP PAS 37/18 cold-boot, shared IPCC, SMP2P, SMMU compute-cb@1, GLINK, and FastRPC UserPD / reverse listener.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurCdsp/BaldurCdspPas.cpp)
- `source`: [Freestanding Hexagon v81 HVX-128B FP16 GEMM \(Q6\_Wqf32\_vmpy\_VhfVhf\) and smoke kernels.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurHTP/kernels.c)
- `source`: [Deferred AppleVirtIONeuralEngineDevice IOKit bridge and OOL-safe userclient relay.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurANE/BaldurVirtAne.cpp)
- `source`: [Userspace MIL parser/lowering/cache daemon translating AppleNeuralEngine calls onto Hexagon HTP v81.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurANE/baldur_aned.mm)
- `source`: [Dual-track Qualcomm FastRPC userspace library preserving direct LLM/ggml-hexagon/QNN NPU access.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/libcdsprpc.c)

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- A recursive UniXNU checkout, Mu-Silicium, matching OS inputs and a local platform seed. The firmware preflight copies this device overlay.

### Configuration {#packaging-configuration}

- scripts/package.sh maps --os macos to macos-27.3-26C5035r and --os 27 to ipados-27.0.1-24A446. The workflow passes the selected GPU backend explicitly.
- The macOS image uses a 256 MiB payload budget and UEFI chunks for the ramdisk. The board boot image limit is 100663296 bytes. The iPadOS payload budget is 176 MiB.

### Procedure {#packaging-procedure}

- Run the command previews in records/2026-12-23-host.md. For the macOS m2v target, stage the Mesa inputs as shown in README.md.
- Use the package workflow or scripts/package.sh on a prepared build host. Record all revisions and the payload and boot image hashes.

### Development findings {#packaging-findings}

- R177p \(records/2026-12-28-r177p.md\) 12 组主机测试、独立 CDSP、无线回放、W01、W04、VM16K、三属性 AVB2 和 2368 字节 VBMeta 通过。boot\_b 刷前刷后各两次独立读回，打包余量 203234 字节。
- R177o1 \(records/2026-12-28-r177o1.md\) 12 组主机测试、独立 CDSP、无线回放、W01、W04、VM16K、三属性 AVB2 和 2368 字节 VBMeta 通过。boot\_b 刷前刷后各双回读，压缩余量 199671 字节。
- R177n \(records/2026-12-28-r177n.md\) 主机套件、独立 CDSP、W01、W04、VM16K、三属性 AVB2、2368 字节 VBMeta 及 boot\_b 刷前刷后双回读通过。镜像压缩余量 200208 字节。
- R177m \(records/2026-12-28-r177m.md\) 临时版与正式版均通过主机套件、独立 CDSP、W01、W04、VM16K、三属性 AVB2、2368 字节 VBMeta 及 boot\_b 刷前刷后双回读。正式镜像余量 203359 字节。
- R177l \(records/2026-12-28-r177l.md\) W01 新增音频协议对象共十五项、A840 MMIO 500 读 263 写、W04、12 组主机和独立 CDSP、VM16K、AVB2 三属性 2368 字节、双备份和双读回均通过。
- R177k \(records/2026-12-28-r177k.md\) W01 十四对象、A840 MMIO 500 读 263 写、W04、12 组主机和独立 CDSP、VM16K、AVB2 三属性 2368 字节及双备份双读回通过。
- R177j \(records/2026-12-28-r177j.md\) W01 十四对象、A840 MMIO 500 读 263 写、W04、12 组主机和独立 CDSP、VM16K、AVB2 三属性 2368 字节及双备份双读回通过。
- R177i \(records/2026-12-28-r177i.md\) W01 十四对象、A840 MMIO 500 读 263 写、W04、12 组主机和独立 CDSP、VM16K、AVB2 三属性 2368 字节及双备份双读回通过。
- R177h2 \(records/2026-12-28-r177h2.md\) W01 十四对象、A840 MMIO 500 读 263 写、W04、12 组主机和独立 CDSP、VM16K、AVB2 三属性 2368 字节及双备份双读回通过。
- R177g \(records/2026-12-28-r177g.md\) W01 扩展到十二对象，覆盖 ADSP PAS 和 SMP2P。A840 MMIO 500 读 263 写、W04、主机 12 组及 CDSP、VM16K、三属性 AVB2 2368 字节与双备份双回读通过。
- R177f \(records/2026-12-28-r177f.md\) A840 MMIO 指令核验 500 读 263 写。12 组主机与 CDSP、W01 十对象、W04、VM16K、三属性 AVB2 2368 字节与双备份双读回通过。
- R177e \(records/2026-12-28-r177e.md\) 主机 12 组及独立 CDSP、W01 十对象、W04、VM16K、三属性 AVB2 2368 字节与双备份双回读通过。
- R177d \(records/2026-12-28-r177d.md\) VtHost 编译约束与两处读取拆分后消除 W01 四条带回写读取。主机 12 组与 CDSP、W01 十对象、W04、VM16K、三属性 AVB2 2368 字节和双备份双回读通过。
- R177c \(records/2026-12-28-r177c.md\) build-baldur-av1.sh 构建 ARM64 应用、探针和检查程序。签名、读取路径 ASan/UBSan、12 组主机检查和独立 CDSP 通过。
- R177b \(records/2026-12-28-r177b.md\) W01 首次拦截格式化循环的后索引读，拆分后重编。主机 12 组及 CDSP、W01 九对象、W04、VM16K、三属性 AVB2 2368 字节及双备份双回读均通过。
- R177a \(records/2026-12-28-r177a.md\) PON 套件增加分区、短记录与 DDR 表边界检查。主机 12 组及 CDSP、W01 九对象及 A840 497 读 263 写、W04、VM16K、AVB2 2368 字节与双备份双回读通过。
- R177 \(records/2026-12-28-r177.md\) 补查三个休眠与 CPUCP 对象，修正邮箱写回指令。主机 12 组及 CDSP、W01 九对象及 A840 497 读 263 写、W04、VM16K、AVB2 2368 字节与双备份双回读通过。
- R176z \(records/2026-12-28-r176z.md\) 12 组与独立 CDSP、W01 六对象及 A840 497 读 263 写、W04、VM16K、三属性 AVB2 2368 字节、双备份与双回读通过。
- R176y \(records/2026-12-28-r176y.md\) 主机 12 组及 CDSP、W01 六对象和 A840 491 读 262 写、W04、VM16K、三属性 AVB2 2368 字节及 boot\_b 双备份与双回读均通过。
- R176x \(records/2026-12-28-r176x.md\) 主机 12 组、单独 CDSP、W01 六对象与 A840 482 读 259 写、W04、VM16K、AVB2 三属性 2368 字节、boot\_b 双备份和双读回均通过。
- R176w1 \(records/2026-12-28-r176w1.md\) R176w 和 R176w1 均通过 12 组主机测试、独立 CDSP、W01/W04、VM16K、三属性 AVB2 2368 字节及 boot\_b 双备份与双回读。空目录重编高精度来宾与测试镜像一致。
- R176v2 \(records/2026-12-28-r176v2.md\) R176v、R176v1、R176v2 均通过主机 12 组、单独 CDSP、W01/W04、VM16K、AVB2 三属性 2368 字节以及 boot\_b 双备份和双读回。
- R176u1 \(records/2026-12-28-r176u1.md\) R176u、R176u1 均通过 12 组主机及 R173 CDSP、W01/W04、VM16K、AVB2 三属性 2368 B、boot\_b 双备份和双读回。
- R176t \(records/2026-12-27-r176t.md\) 12 组主机与 R173 CDSP、W01/W04、VM16K、AVB2 三属性 2368 B 通过。boot\_b 两份旧备份与两次新镜像读回均匹配。
- R176s \(records/2026-12-27-r176s.md\) 新增用户态 AV1 MP4 依赖检查和副本修正工具，M4 及平板产物一致。工具 ASan/UBSan、12 套主机及 R173 CDSP 通过。内核未变，无刷写。
- R176r \(records/2026-12-27-r176r.md\) 12 套主机及 R173 CDSP、W01/W04、VM16K、AVB2 三属性 2368 B、boot\_b 刷前后各两次 96 MiB 回读通过。
- R176q1 \(records/2026-12-27-r176q1.md\) 可选构建静态 BusyBox 来宾。12 套主机及 CDSP、W01/W04、VM16K、AVB2 三属性 2368 B、boot\_b 刷前后各两次回读均通过。
- R176p1 \(records/2026-12-27-r176p1.md\) 首版和修订版分别验证 12 套主机及 CDSP、W01/W04、VM16K、AVB2 三属性 2368 B。两次仅写 boot\_b，刷前后各两次全量回读。
- R176o \(records/2026-12-27-r176o.md\) 12 组主机及 CDSP 专项、W01/W04、A840 415 读和 226 写、VM16K、AVB2 三属性 2368 B 均通过，boot\_b 刷前后各两次完整回读。
- R176n \(records/2026-12-27-r176n.md\) 12 组主机测试、CDSP 专项、W01/W04、A840 416 读和 226 写、VM16K、AVB2 三属性 2368 B 通过。仅写 boot\_b，前后各两次回读。
- R176k1 \(records/2026-12-27-r176k1.md\) 两版均在 M4 完成 12 组主机套件、R173 CDSP、W01/W04、A840 406 读和 226 写、VM16K、AVB2 三属性 2368 B，刷前刷后各双读回。
- R176j \(records/2026-12-27-r176j.md\) M4 12 组主机套件、CDSP、W01/W04、VM16K、AVB2 三属性 2368 B 及前后双读回通过。安装新版启动器和独立来宾示例，未发布依赖或二进制。
- R176i \(records/2026-12-27-r176i.md\) A840 额外检查 400 处读和 226 处写。12 组主机套件、CDSP、W01/W04、16 KiB 页、三属性 AVB2 2368 B 和前后双读回通过。
- R176h \(records/2026-12-27-r176h.md\) 12 组主机套件、CDSP、W01/W04、VM16K、三属性 AVB2 2368 B 和刷前刷后双读回通过。安装新版 baldur-vm 与 baldur-cam。
- R176g \(records/2026-12-27-r176g.md\) 主机 12 组、R173 CDSP、W01/W04、VM16K、AVB2 三属性 2368 B 和刷前刷后双份全读回通过。平板安装 CLI 和 ELF 示例。
- R176f \(records/2026-12-27-r176f.md\) 主机 12 套及 R173 CDSP、W01/W04、VM16K、三属性 AVB2 2368 B、HPD No、刷机前后双读回均通过，平板 CLI 已更新。
- R176e \(records/2026-12-27-r176e.md\) M4 12 套主机测试、R173 CDSP、W01/W04、VM16K、三属性 2368 B AVB2、HPD No、刷前刷后双读回通过。独立汇编的 632 B 监控程序在内核中匹配一次。
- R176d \(records/2026-12-27-r176d.md\) M4 独立交叉编译 CLI 与两个来宾示例，源文件已入仓。12 套主机测试、R173 CDSP、W01/W04、VM16K、三属性 2368 B AVB2、HPD No 与刷前刷后双读回通过。
- R176c1 \(records/2026-12-27-r176c1.md\) 两版均通过 12 套主机测试、CDSP、W01/W04、VM16K、AVB2 三属性 2368 B、HPD No、旧镜像双备份、写后双读回与内核 UUID 核对。
- R176b \(records/2026-12-27-r176b.md\) 主机 12 套件、CDSP、W01 六对象、W04、VM16K、三属性 AVB2 2368 B、HPD No、刷前备份和刷后双读回通过。
- R176a1 \(records/2026-12-27-r176a1.md\) 12 组主机测试、CDSP、W01 六对象、W04、VM16K、三属性 2368 B AVB2、HPD No、旧镜像双备份、新镜像双读回和 UUID 对照通过。
- R176 \(records/2026-12-27-r176.md\) 主机 12 组、CDSP、W01 六对象、W04、VM16K、AVB2 三属性 2368 B、双备份与双回读均通过。最终内核中的 312 B 来宾指令与独立汇编结果逐字节一致。
- R175z1 \(records/2026-12-27-r175z1.md\) 内屏实机通过 12 组主机测试、R173 CDSP、W01 六对象、W04、VM16K、AVB2 三属性 2368 B、旧镜像双备份、新镜像双读回与重启 UUID 对照。
- R175y \(records/2026-12-27-r175y.md\) Boot SHA-256 1bcc2584d771366de50a5d23bf7c26e01fd23cd45dd6284bd19b19ece585f4cb, kernel UUID 6D87C818-F5CB-30F2-AEBD-A96FEC53AE47. W01, W04, VM16K and 2368 B AVB2 with three properties passed. The boot header matched and 251561 B remained. Two 96 MiB backups and two readbacks passed.
- R175x \(records/2026-12-27-r175x.md\) Boot SHA-256 762195025e95d81787b02914e259edf6e1a4b8fda90db4696cd8630b61add137, kernel UUID 38BA5263-C717-366D-B042-3B4BD3CDFC91. Six W01 objects, W04, VM16K, three AVB2 properties and 2368 B VBMeta passed. Unchanged header and 251296 B free. Two 96 MiB backups and two verified readbacks.
- R175w \(records/2026-12-27-r175w.md\) Boot SHA-256 79d79991e159d4a5859d5f65c1254b25ab3f3c1eeafa4f9e7875c80944dade2b, kernel UUID 7D8E52A7-B8BD-3713-9375-CFC15E0D5030. Six W01 object checks and W04 passed with VM16K and 2368 B three-property AVB2 metadata. Identical boot header, 255414 B remaining, two independent 96 MiB readbacks passed.
- R175v \(records/2026-12-27-r175v.md\) Boot SHA-256 297258d8a755490ff3c2aecbf01d7ba8f68b67223b7e560eb36752929710709c, kernel UUID 9341640C-6735-3ADF-B3F5-2F27ED2EABD0. Passed six W01 object checks, W04, host validation, VM16K, three-property AVB2 with 2368 B VBMeta, unchanged header and independent 96 MiB readbacks. Remaining space 257880 B.
- R175u \(records/2026-12-27-r175u.md\) Boot SHA-256 25b5f8f77bdffb15e6f9b6236051d07aab3ba4748bcf0117307795f7a30efff4, kernel UUID 8ED63197-CD46-3EE2-9897-A563EAE7E50C. Host tests, W01/W04, VM16K, AVB2 with three properties and 2368 B VBMeta, unchanged boot header and two independent 96 MiB readbacks passed. 258104 B free.
- R175t \(records/2026-12-27-r175t.md\) R175t4 boot\_b SHA-256 e9251d6f556d1dacab89298be26642fd5521a248506cffc5699644b9ee6674cf, kernel UUID 44EA8182-8357-3D18-95EE-64CA0E3FCDB5. Gate checks, host suites, VM16K, AVB2 with 3 properties and 2368 B VBMeta, zero header differences, 259094 B remaining and two independent 96 MiB readbacks passed.
- R175s \(records/2026-12-27-r175s.md\) Final R175s4 boot\_b SHA-256 5433b0868dcc97080808f076daf164188e926ecc354a4a5784b6d2072646f4ec, runtime UUID BE5CD676-9D2B-3767-8B54-C10A74E34FF1. AVB2 retained 3 properties and 2368 B VBMeta with zero header differences, UNXNFAT1 margin 259568 B. W01, W04, host suites and two independent full readbacks passed.
- R175r \(records/2026-12-27-r175r.md\) Verified single- and eight-worker ELF builds and installed the user-space service and eight-worker skel.
- R175q \(records/2026-12-27-r175q.md\) Built both standalone llama.cpp variants from fresh output directories. Single and eight-worker QuRT ELF checks passed. Installed the new eight-worker skel with no boot partition writes.
- R175p \(records/2026-12-27-r175p.md\) Host and sanitizer suites passed. W01 zero on three objects, W04 deferred only, AVB2 three properties, VBMeta 2368 B. Verified two 96 MiB backups and two independent installed image reads. SSH returned on the expected kernel.
- R175o \(records/2026-12-27-r175o.md\) Both build options compiled in fresh directories from the same llama.cpp revision. The new path uses upstream host descriptors, disables stub execution and retains the existing eight-worker v81 skel.
- R175n \(records/2026-12-27-r175n.md\) Rebuilt the single-worker and eight-worker skels. Updated the reproducible llama.cpp build for packing at load and unmapping at model destruction. No boot partition changes.
- R175m \(records/2026-12-27-r175m.md\) The R175m VM16K image passed W01 and W04, header comparison, three AVB properties and 2368 B VBMeta. Boot B matched two separate 96 MiB reads both before and after the update.
- R175l \(records/2026-12-27-r175l.md\) R175k trial and R175l both passed VM16K, W01/W04, three AVB properties and 2368 B VBMeta. Two independent 96 MiB backups and two readbacks matched for each update.
- R175j \(records/2026-12-27-r175j.md\) Three AVB properties, 2368-byte VBMeta, W01/W04, VM16K and 263708 bytes of headroom verified. Independent 96 MiB reads matched in both pairs before and after the boot\_b update.
- R175i \(records/2026-12-27-r175i.md\) The ANE build script produces a signed baldur-ane-compare for paired fixed and varied-input runs. The SDK-free one-worker and HAP eight-worker DSP builds passed QuRT ELF checks. No boot image change.
- R175h \(records/2026-12-27-r175h.md\) Boot image margin 262515 bytes. All three AVB2 properties retained with 2368-byte VBMeta and the same 4096-byte header. Two independent 96 MiB readbacks matched f90e88be.
- R175g \(records/2026-12-27-r175g.md\) R175g boot\_b has 264490 bytes of margin and 2368-byte VBMeta with all three properties unchanged. Two independent SHA-256 readbacks matched the candidate.
- R175f \(records/2026-12-27-r175f.md\) Three AVB properties and 2368-byte VBMeta. R175f retained 264870 bytes of margin. Both independent 96 MiB readbacks matched.
- R175b \(records/2026-12-27-r175b.md\) Stored and checked both previous boot images, verified AVB2 and independently read back each new 96 MiB image twice. R175b left 267104 bytes in the embedded payload.
- R173 links libBaldurCdsp.a via board.toml / configs/baldur\_macos\*\_defconfig and compiles deferred BaldurVirtAne.late.o \(\_\_mod\_deferred only, zero \_\_mod\_init\_func\) inside libBaldurMacos27Services.a \(Macos27Services.cpp starts baldur\_cdsp\_start + baldur\_ane\_start\). Deployed live VM16K R173k kernel \(kernel.macho SHA a517b21e, runtime kern.uuid 69750F20-CDEF-33D3-9724-11B45BFE010F, UNXNFAT1 55.58 MiB margin 267352 B, 3-prop AVB2 VBMeta 2368 B, boot-r173k.img SHA 30a0e389, avbtool verify\_image PASS\) via double-readback boot\_b, and compile-verified the post-R173k BaldurVirtAne OOL fix in full VM16K kernel \(kernel.macho SHA f07f260e, W01/W04 gates GREEN\). See records/2026-12-27-r173.md.
- R172 / R172b / R172c appends patches/xnu/core/0024-baldur-platform-sleep.patch to patches/xnu/core/series and packages clean VM16K R172c kernel \(kernel.macho SHA eba83888, runtime kern.uuid 1AF79F24-A7A4-35CD-9EE1-2CD310A0BB2F, UNXNFAT1 55.55 MiB margin 302639 B, 3-prop AVB2 VBMeta 2368 B, boot-r172c.img SHA 810d8ad9, avbtool verify\_image PASS\), deployed online via double-readback boot\_b \(backing up R172b 4a0904d0\). See records/2026-12-27-r172.md.
- R167 appends patches/xnu/core/0021-baldur-c4.patch to patches/xnu/core/series \(verified matching \#0xba5 PAC disassembly between \_cpu\_idle and \_baldur\_c4\_prepare\) and packages clean VM16K R167 kernel \(kernel.macho SHA 5729336d, runtime kern.uuid 7BE13F4C-7FB9-34E0-896F-97D9C47ED3C3, UNXNFAT1 margin 341343 B, 3-prop AVB2 VBMeta 2368 B, boot-r167.img SHA ad92f7e9, avbtool verify\_image PASS\), deployed online via double-readback boot\_b. See records/2026-12-26-r167.md.
- R166 adds pre-userspace Iris VPU 4.0 + VtParavirt readiness barrier in Macos27Services.cpp and packages clean VM16K R166 kernel \(kernel.macho SHA 5465cffa, runtime kern.uuid 63AFD267-3412-39DD-BDD3-9E235265CF1F, UNXNFAT1 margin 348923 B, 3-prop AVB2 VBMeta 2368 B, boot-r166.img SHA 732f290a\), deployed online via double-readback boot\_b. See records/2026-12-26-r166.md.
- R164 packages clean VM16K R164f kernel \(kernel.macho SHA 68543ec9, inner UUID 30ADEF77-07ED-327E-95E2-58870675E572, UNXNFAT1 margin 369345 B, Android v4 4096 B boot\_signature pad, 3-prop AVB2 VBMeta 2368 B, boot-r164.img SHA 5b61a14e\) and 18 MiB GMEM BaldurNativeMetal.bundle \(SHA 11502e95, CDHash 1a82ed28\) in native.GPU/native.TRU, deployed online via double-readback boot\_b. See records/2026-12-26-r164.md.
- R163 extends Macos27Services.cpp to publish IOResources.BaldurLastFlight alongside BaldurBootResetReason and packs clean VM16K R163 boot.img \(inner UUID 677C55F4-37B0-35B6-AAD6-BE4D1149540C, all 12 segments 16 KiB aligned, UNXNFAT1 margin 395745 B, 3-prop AVB2 VBMeta 2368 B, SHA b340bf6d\). See records/2026-12-26-r163.md.
- R159/R160 adds BaldurFairPlayIdentity.&\#123;h,cpp&\#125;, 0020-baldur-builtin-boot-args.patch \(PE\_builtin\_boot\_args defaults for aks-sls=0 / aks-refkey=1 / vmm-hide\), and packages clean VM16K R160g boot.img \(inner UUID 2E91570A-B77E-3090-8000-EC4614727D81, 11 16 KiB-aligned segments, cs\_native4k\_prepare absent, \_baldur\_ufs\_boot\_update + \_baldur\_iris\_hfi\_set\_dbg\_cb bound, UNXNFAT1 margin 632186 B, 3-prop AVB2 VBMeta 2368 B, SHA e7dff46b\) with NativeMetal V2 default desktop; Apple ID login and double-readback online boot\_b deployment verified live. See records/2026-12-26-r159.md and records/2026-12-26-r160.md.
- R158 packages clean VM16K macOS 27.3 kernel with libBaldurVideo.a force-loaded \(inner UUID F5F75B8B-EDBE-3415-A6FC-D6029C517CCE, 11 16 KiB-aligned segments, cs\_native4k\_prepare absent, RootAnchor/BaldurBootGpt byte-identical to R157, UNXNFAT1 margin 667580 B, 3-prop AVB2 VBMeta 2368 B, SHA 3e4340ad\), passing BaldurBootUpdate.h::validImage\(\) and double-readback online boot\_b deployment. See records/2026-12-25-r158.md.
- R157 packages clean VM16K macOS 27.3 kernel with BaldurMicHw.o \(zero \_\_mod\_init\_func, zero FP/NEON\), inner UUID 397EB112-4637-3A4B-8AB2-404103804B9C, 11 16 KiB-aligned segments, UNXNFAT1 margin 679664 B, 3-prop AVB2 VBMeta 2368 B \(SHA 428d907e\), passing BaldurBootUpdate.h::validImage\(\) and double-readback online boot\_b deployment. See records/2026-12-25-r157.md.
- R156 packages the VM16K macOS 27.3 kernel with --page-size=16384 \(all 11 LC\_SEGMENT\_64 segments 16 KiB aligned, inner UUID E7F167E1-4641-303B-A182-55002CF953C7, cs\_native4k\_prepare absent, UNXNFAT1 margin 684831 B\) into Android v4 boot.img with 4096 B boot\_signature block \(VBMeta offset 61710336, VBMeta size 2368 B, all 3 AVB2 properties, SHA 6fc5d14e\) verified against BaldurBootUpdate.h::validImage\(\) and double-readback online boot\_b deployment. See records/2026-12-25-r156.md.
- R152 confirmed TB323FU ABL requires all three AVB2 properties \(os\_version, fingerprint, security\_patch; VBMeta size 2368 B\) on boot\_b; omitting fingerprint/security\_patch \(2176 B\) triggers Load Error and slot-unbootable:b. Re-signed R152 boot.img \(a0499ee6, inner UUID 920E0406-EAFB-3633-B6BF-BE58B173930E, UNXNFAT1 margin 704076 B\) booted cleanly after single-bit boot\_b attribute recovery and full 24576-sector readback verify. See records/2026-12-25-r152.md.
- R151 publishes IOResources.BaldurBootResetReason via Macos27Services and packs a full AVB2 SHA256\_RSA4096 signed 96 MiB boot.img \(55.17 MiB UNXNFAT1 payload, 707202 B margin, inner kernel UUID F2A9E933-9916-32D3-974A-C86EAD284679\) with BALDUR\_BOOT\_GPT bound \(\_baldur\_ufs\_boot\_update verified\) and R145 dual-driver layout preserved. Deployed on Y700. See records/2026-12-25-r151.md.
- The dry runs selected the expected profiles. The wrapper prints 16k for both OS aliases unless explicitly overridden, while both base defconfigs disable CONFIG\_XNU\_ARM64\_16K\_PAGES. The parsed board page size is 4096.
- The macOS services can load a requested A840 firmware file before the precache pass finishes. The Ethernet service obtains its initial address from the board Wi-Fi provider before association. The m2v builder applies four device patches to its private AdrenoMetal checkout.

### Completion criteria {#packaging-completion}

- A clean build produces the payload and a boot image within the partition limit. Verify the generated kernel page size and archive set.

### Current limits {#packaging-limits}

- The 2026-12-23 host checks covered command selection. The local desktop and panic images cannot be reproduced from these checks alone.

### Next action {#packaging-next_action}

- Build the macOS override on a supported host from a clean revision. Keep the build log, final kernel config and image hashes together.

### Evidence {#packaging-evidence}

- `host`: [Preview selected macos-27 and m2v. No image was built.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/records/2026-12-23-host.md)
  Command: <code>bash scripts/package.sh --dry-run --os macos --gpu-backend m2v --unixnu ../UniXNU --uefi ../uefi-baldur</code>. Revision: `4d5d1c84eede23c2b9b778871a1766c41430d6fb`.
- `source`: [Specifies the firmware checkout, staging and package arguments.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/.github/workflows/package.yml)
- `source`: [Resolves the profile and invokes unixnu release.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/package.sh)
- `source`: [Stages the Core Image header, cache, asynchronous compilation and reflection patches.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/build-baldur-adreno-metal.py)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Stock serial console disabled. Diagnostics rely on the UniXNU/DarwinBoot/BaldurEarlyConsole paths \(USB CDC console via DWC3 0x0a600000, qscratch 0x0a6f8800, GCC page 0x139000, IRQ 133, SMMU SID 0x40\).
- The stock device baseline is in device/host-probe-20261220.txt. scripts/win-edl-readonly.py is the read-only helper.

### Configuration {#diagnostics-configuration}

- board.toml \[payload\] kernel\_args carry baldur-early-console=1, baldur-usb-cdc=1, stderr-log=1, debug=0x14e.
- tools/ci\_audit.py performs offline repo checks. The M2, M3 and M4 documents under docs/ describe logging and handoff.

### Procedure {#diagnostics-procedure}

- python3 tools/ci\_audit.py \(offline\).
- Run scripts/probe-device.sh for the Android baseline. Capture the boot arguments and exception registers on the target OS.

### Development findings {#diagnostics-findings}

- R177p \(records/2026-12-28-r177p.md\) 分别记录 CX 初值、校准补偿、回读、五路掩码与运行时计数。对照 CPU 和 GMU 的时钟增量，初值寄存器不用于统计驻留。
- R177o1 \(records/2026-12-28-r177o1.md\) 在 M4 上回放重复开无线导致的丢包，修复后两包入队。电源管理失败分支十例的错误数从八降为零。实机记录保留连接的状态码。
- R177n \(records/2026-12-28-r177n.md\) 73 份 GPU 时钟采样中 CX\_MISC 全为 0，GMU 相对首个 CPU 读数多 14646 至 14952 个计数。首读五个 AHB 配置为 0。
- R177m \(records/2026-12-28-r177m.md\) 只读 GPU 诊断增加 protect63。混合负载采样 55 次与四轮唤醒后均为 80027c06，ifpc\_xo4 为 0。
- R177l \(records/2026-12-28-r177l.md\) hw.baldur\_sleep\_proxy 增加 lp0=00050050/0/0，分别表示地址、启动请求和撤销返回值。通过原有 TCS 1 轮询核对完成位。
- R177k \(records/2026-12-28-r177k.md\) PM 回复队列按保留的订阅对象匹配本轮未应答项。实机验证 sleep detach 的 done=0、done=1 和正常应答不重复处理。
- R177j \(records/2026-12-28-r177j.md\) 新增 pm\_priority、pm\_us、pm\_cancel。0026 在超时边界核对原始通知表，定位序号 127、槽 49 的未应答订阅。取消路径只有主机状态测试。
- R177i \(records/2026-12-28-r177i.md\) hw.baldur\_dvfs 增加 ui\_kicks、app\_batches 和 ml\_requests。分开记录锁屏、已解锁桌面、前台视频和窗口移动，按驻留时间加权。
- R177h2 \(records/2026-12-28-r177h2.md\) hw.baldur\_sleep\_window 按唤醒代次报告四个子系统驻留，hw.baldur\_sleep\_ddr 取原始 DDR 计数。检查四对 ISB 和 MRS，增加视频准备请求数、耗时及丢帧计数。
- R177g \(records/2026-12-28-r177g.md\) hw.baldur\_sleep\_stats 增加两方向返回码、写后读取值和发送计数，发送成功只代表本端结果。
- R177f \(records/2026-12-28-r177f.md\) hw.baldur\_gpu\_ifpc\_diag 增加 ifpc\_ack、minbw、fw\_features、idle\_word。早期功能位为 0，此后读到位 9 和 20。时序及缓存可见性需区分。
- R177e \(records/2026-12-28-r177e.md\) hw.baldur\_sleep\_rsc 记录三个采样点的活动状态、四组命令、PON 实时和锁存读数。DRV2 版本 00040300，配置 800c8104，每组 16 条。
- R177d \(records/2026-12-28-r177d.md\) av1wait 分别统计启动、已达原截止时间和出帧重计。24 次冷启动的三个增量为 317、14、359。
- R177c \(records/2026-12-28-r177c.md\) baldur-av1-probe 新增 --original，核对目标帧 PTS 及两平面 CRC，单列失败样本。
- R177b \(records/2026-12-28-r177b.md\) 四个超范围值被拒绝。每次启动仅保留六个 DSP 阶段的首份记录，读取接口不会重发 AOP 请求。
- R177a \(records/2026-12-28-r177a.md\) 七项 SMEM 独立返回状态。六项可读，modem 返回 -7。区分未闭合区间和累计值。
- R177 \(records/2026-12-28-r177.md\) 按需查询，不在休眠中发送 SCMI。五轮 15 次采样均成功，CPU0 的 C4 计数偶有延迟，使用 2 秒复查。
- R176z \(records/2026-12-28-r176z.md\) vrb 六项区分发布、寄存器、固件指针、长度、回写及联合验证。一次带宽条件变化中止配对，恢复后四对完整。
- R176y \(records/2026-12-28-r176y.md\) 使用 19.2 MHz CNTVCT 计时。HFI 中位数 62.474 至 49.115 微秒，PERF 64.375 至 13.490 微秒，含主机轮询。解锁后 15/32 次带宽读数已变为 1。
- R176x \(records/2026-12-28-r176x.md\) 新增两种门宽的硬件计频，恢复时比较选择器、分频、门控和 PLL0 配置。读数以 kHz 记录。163 次计频均恢复，1 组起始读数因日志滚动缺失。
- R176w1 \(records/2026-12-28-r176w1.md\) 按核输出边沿、唤醒、登记竞争和超时。纯轮询 14 例确认管理与两条代理中断均关闭。普通与高精度来宾共 512 次定时对照。
- R176v2 \(records/2026-12-28-r176v2.md\) 后摄保留复位 ID、GT9764 控制读数、剩余电源请求、行步幅与尾部检查。实机定位 0xee38 和 5100 字节行长问题。未移动镜头。
- R176u1 \(records/2026-12-28-r176u1.md\) 增加 dcvs\_checked、hfi\_perf、hfi\_bw、vote 和 TCS1/3/5/9 的数据。实机 GMU 表回读行数为零，禁用差异结论。
- R176t \(records/2026-12-27-r176t.md\) 新增 vcpus、cpu1\_runs、cpu1\_active、cpu1\_state、cpu1\_rc 和 joined。70 次命令覆盖轮询和中断，验证输出边界及退出码。
- R176s \(records/2026-12-27-r176s.md\) 播放器探针增加 direct 与 all，逐个核对实际 PTS 及 Y、UV CRC。两种位深全部非关键帧耗时中位数 162.9275 和 166.6335 ms。
- R176r \(records/2026-12-27-r176r.md\) 新增 AVPlayer 输出时钟、定位、取消与双平面 CRC 检查。四轮播放最大间隔 89.703–96.290 ms，驱动 4392 帧进出相等，err=0。未测上屏帧率。
- R176q1 \(records/2026-12-27-r176q1.md\) 新增 reused、pool\_bytes。实机 11280 B 命令输入，33824 B 逐字节一致。退出码及超长拒绝通过，M4 ASan/UBSan 回放通过。
- R176p1 \(records/2026-12-27-r176p1.md\) 通过 ramoops 回收来宾控制台。实机 34503 B 输入逐项匹配。1415 次接收等待中有 446 次触发 1 ms 重查，无整笔事务超时。
- R176o \(records/2026-12-27-r176o.md\) 主标记 004c4652，恢复心跳序号 87 和九个阶段时间戳。GPUCC 五处原值按请求前后及运行期分别回读。
- R176n \(records/2026-12-27-r176n.md\) 冗余心跳恢复保留 panic 优先级。实测主记录标志 000c4650 丢四位，仍恢复序号 103。两次重启九阶段各 9/9 一致。
- R176m \(records/2026-12-27-r176m.md\) QEMU 常规 12/12，提前置位 PPI 27 的 5 次都只忽略一次。实机 320+320 次空输入、200 次配对、20 次 128 块和 20 次安装版通过。
- R176l \(records/2026-12-27-r176l.md\) 以独立 libdav1d 解码结果核对每个 IOSurface 有效行。M4 1200 帧全部通过，修改首帧 UV 参考值后正确报错。
- R176k1 \(records/2026-12-27-r176k1.md\) 首版正常重启后恢复 6/9 个阶段，修订版 9/9 时间戳一致，旧互补对均无效。心跳头仍可能显示错误的 cold，不能单独据此识别复位原因。
- R176j \(records/2026-12-27-r176j.md\) 实测 IAR1 后运行优先级偶读 0xff，入口增加 dsb sy 与 isb 后保留断言通过。区分 EL1 异常和完成，报告中断、唤醒和工作块数。
- R176i \(records/2026-12-27-r176i.md\) hw.baldur\_gpu\_ifpc\_diag 增加冷启动序列、GBIF 实时应答、RSC 忙状态和 TCS 位图。前摄队列溢出通过 reader-overrun 单独报告。
- R176h \(records/2026-12-27-r176h.md\) 新增 11 个阶段的主机微秒计时、vm\_active 和 vm\_floor。息屏对照与默认各 550 次中断，定时回退分别为 396 与 172 次。
- R176g \(records/2026-12-27-r176g.md\) 50 次 ELF 往返中位 2897.5 µs，最大 38763 µs，最初五次共 83 次 RX 定时回退。
- R176f \(records/2026-12-27-r176f.md\) 增加 RX 路由、交付次数、等待、序号变化和定时回退统计。50 个中断样本合计 550 次中断、13 次定时回退，最长往返 19.515 ms。
- R176e \(records/2026-12-27-r176e.md\) hw.baldur\_rm\_status 报告 paged 及 sctlr，分页实测 0x30d01985。新增 GX 请求、应答、等待次数和中断状态。
- R176d \(records/2026-12-27-r176d.md\) hw.baldur\_rm\_status 提供时钟、退出原因、数据长度及资源回收情况。命令行分开输出结果、来宾耗时和主机往返耗时。
- R176c1 \(records/2026-12-27-r176c1.md\) 保留 R176c 默认和仅抬升 DDR 时各一次第 32 帧超时记录，补充两个 CPU 簇的频率回读、计数器刷新前后值、逐帧转换耗时和交付间隔。
- R176b \(records/2026-12-27-r176b.md\) 来宾中断记录 IAR、SPSR 来源和计时。19.2 MHz 下 4110 至 67058 ticks。GPU 诊断仅采集已知版本的状态，未执行裸释放。
- R176a1 \(records/2026-12-27-r176a1.md\) 初版因相邻亮度不等误报，修订后检查全部 307200 个亮度值并比较取样方式一致的色度，同时保留不等亮度的计数和位置。
- R176 \(records/2026-12-27-r176.md\) 新增 24 份分散存放的心跳头供原三份受损时逐位表决，保留原校验和 panic 优先级。同一镜像重启实测 heartbeat-spread seq=74 up\_ms=136845，通过原校验。
- R175z1 \(records/2026-12-27-r175z1.md\) 重启心跳校验失败时记录三副本差异、序号与保存的校验值。前一轮曾损坏，本轮通过原有多数表决恢复 seq=115。
- R175y \(records/2026-12-27-r175y.md\) The existing R159 suite checks the two RAW10 page tables including holes and duplicate mapping rejection. The camera status includes buffer completion, fault, guard and test pattern samples. A previous warm-reset heartbeat again failed checksum validation.
- R175x \(records/2026-12-27-r175x.md\) RM transactions match a sequence and message ID and retain pending requests across timeouts. Final seq=43, held=0, pending=0. Host tests covered late replies, retries and allocation rejection. The previous warm-reset heartbeat had an invalid checksum and is inconclusive.
- R175w \(records/2026-12-27-r175w.md\) The new query found TX/RX IRQs 992/993 and two 8 x 240 byte RM queues without a /hypervisor device tree node. No capability identifiers are exported. No guest was created.
- R175v \(records/2026-12-27-r175v.md\) Added register-level CCI FIFO tests in the R159 host suite, including a NACK and an incorrect width. Camera status reports the first failing register and observed mode. CAMCC PLL0 mode/op/L/alpha/user was 100/0/480000/0/9 before programming the sensor.
- R175u \(records/2026-12-27-r175u.md\) Compared GMU idle snapshots with firmware gates and observed xHCI reads around MFINDEX wrap at about 2.048 s intervals using ktrace. Restored the tracing threshold to 2400 ticks.
- R175t \(records/2026-12-27-r175t.md\) The R175t3 flight recorder recovered heartbeat-tmr with ifpc=a8404002, plen=0. Phase 2 follows PERF\_CLR and its barrier. No post-wait power sample or panic text survived. Normal IRQ builds reject this release experiment.
- R175s \(records/2026-12-27-r175s.md\) Recover the IFPC word and complement separately from a damaged panic tail. Added SS3 return, duration and short-wait counters. Verified 0/4/8/12/16/24/32-byte monotonic clock requests against M4 Max behavior.
- R175r \(records/2026-12-27-r175r.md\) Host and sanitizer checks passed. Paired peak indices matched and 429 HTP evaluations completed in the final nine-token run. After idle, maps=0 close=9/0 fail=0.
- R175q \(records/2026-12-27-r175q.md\) Matched all rows over 300 alternating vectors, smoke and host sanitizer tests passed. tg64 reached 17.546 versus 13.173 tok/s. tg32 averaged 16.121 versus 12.462. Default CoreML peak indices matched. CDSP maps=0 close=50/0.
- R175p \(records/2026-12-27-r175p.md\) Twelve 2 s idle-release and htp-smoke alternations passed, 1260 HTP evaluations, all 24 mapping checks zero. Default fixed MLP won 32/32 and LM head 4/4. Varying MLP won 20/24 at startup and 30/32 on the fast profile. All peak indices matched.
- R175o \(records/2026-12-27-r175o.md\) Three four-thread tg16 samples averaged 7.273448 tok/s on the hybrid path and 14.010408 on CPU. With the high floor these were 7.465621 and 12.878762. CDSP maps=0 close=61/0 after exit. Host sanitizer suites passed.
- R175n \(records/2026-12-27-r175n.md\) Host suites and QuRT ELF checks passed. Exact synthetic results for 576 rows. Three tg16 runs averaged 7.756 tok/s via HTP and 15.044 on CPU with four threads. CDSP maps and failures were zero after release.
- R175m \(records/2026-12-27-r175m.md\) Host and sanitizer suites, 1024 byte routing permutations and QuRT ELF checks for both builds passed. Twelve two-second idle pairs with 1260 HTP evaluations and 12 independent smoke passes. Added the default benchmark argument to test the stock CoreML loader with no explicit device selection.
- R175l \(records/2026-12-27-r175l.md\) Host and sanitizer suites passed. Twelve two-second idle pairs produced 1260 HTP evaluations and 12 standalone smoke passes. No relay failures or timeouts. Under startup load the first four MLP rounds lost to CPUOnly.
- R175j \(records/2026-12-27-r175j.md\) Sanitizer suites passed. Twelve two-second release and standalone smoke pairs completed. 8016 relays reported zero errors and timeouts, CDSP closed 33 sessions without failure and returned to zero mappings.
- R175i \(records/2026-12-27-r175i.md\) ASan, UBSan and W01/W04 passed. Following a failed stress pass, the session retries Busy before admission. Sixteen consecutive pairs produced 1664 DSP replies and 16 smoke passes with zero timeouts or residual maps. The kernel recorded eleven additional relay errors.
- R175h \(records/2026-12-27-r175h.md\) W01/W04 and host sanitizers passed including a channel permutation test. Both one- and eight-worker builds passed ELF checks. Twelve alternating two-second release and smoke pairs closed with zero remaining mappings.
- R175g \(records/2026-12-27-r175g.md\) Verified W01/W04 and host sanitizers. Full LM head comparison across 128256 values exposed a half-precision rounding carry bug. Correct rounding reduced maximum absolute error from 0.25097656 to 0.00195312.
- R175f \(records/2026-12-27-r175f.md\) W01, W04 and host sanitizers passed for both builds. Captured raw and acknowledged DSI states. Independent Q4\_0 maximum absolute error on seven matrices was 3.81e-06.
- R175d \(records/2026-12-27-r175d.md\) Host ASan and UBSan covered LUT4, biased ReLU and partition tails. Live 64x128x128 GEMM matched all 8192 elements at 0.979 ms. Warm LM head and MLP medians were slower than CPU. Full-model CPU timing was affected by swap.
- R175c \(records/2026-12-27-r175c.md\) MIL parser and lowering passed ASan and UBSan. After the full 28-layer run the relay recorded 867 successes with zero errors or timeouts. Idle release returned maps to zero.
- R175b \(records/2026-12-27-r175b.md\) Host checks cover paired VSync and CDSP TLBI timeout. W01 passed CdspPas, IrisPhase0 and Dpu13. W04 passed VirtAne.late. Added per-stage wake status and close, drain and pinned-page counts.
- R173 adds scripts/check-baldur-r173-cdsp.py --sanitize \(CDSP FastRPC wire protocol, SMMU 1 MiB alignment, reverse listener apps\_std/sub=36, FAT16 cdsp allowlist\) plus BaldurANE host ASan/UBSan suites \(check\_baldur\_mil\_parser, test\_baldur\_mil\_lowering\), and extends check-baldur-r151.py \(10/10 incl. A840 84/48/110 2392 B pwrup\_reglist\), check-baldur-pon.py \(TMR flight recorder\), and check-baldur-r158.py \(LUN 4 dsp\_a/b ext4 reader\); all 6 host sanitizer suites and ci\_audit.py passed. See records/2026-12-27-r173.md.
- R172 extends scripts/check-baldur-r151.py with Tests \#8 \(dual-DSI Stage 1D standby state machine, 9-branch DISP\_CC gating, Patch 0065 60-&gt;120 Hz guard\), \#9 \(Adreno 840 pwrup\_reglist 84/48/65 packing and IFPC OOB hold transitions\), and \#10 \(ArmCpuSleep secondary PSCI\_CPU\_OFF/wake orchestration\); all 10/10 check-baldur-r151.py tests, check-baldur-pon.py, and all standalone host ASan/UBSan suites passed before TB323FU R172c deployment. See records/2026-12-27-r172.md.
- R167 extends scripts/check-baldur-r151.py \(MEMLAT\_TEST verifying golden FNV-1a 0x3A4A3EAD, maps, votes, rollback, PDP status\), scripts/check-baldur-pon.py \(C4/MEMLAT stubs\), and scripts/check-baldur-r159.py \(VP9/AV1 VPU 4.0 geometry, 20-case AV1 OBU parser, 10-case VP9 B.2.1 superframe scanner, multi-packet HFI wrap/truncation/NOSHOW/PSC tests, and C++17 + plistlib dcap/,dca v6 wire verification\); all 8 host ASan/UBSan suites passed before TB323FU R167 deployment. See records/2026-12-26-r167.md.
- R166 extends scripts/check-baldur-r151.py with Test \#7 TOUCH\_TEST \(PASS NT36536 R166: nvt\_latch\_cfg bit preservation &amp; INTR\_ENABLE=0, nvt\_due precedence, nvt\_read\_due ACK-before-SPI ordering, nvt\_defer\_lift, nvt\_same\_touch dedup, and nvt\_rate\); all 8 host ASan/UBSan suites plus baldur-gpu-rotate.mm -Wall -Wextra -Werror passed before TB323FU deployment. See records/2026-12-26-r166.md.
- R165 extends scripts/check-baldur-r151.py \(Test \#8: 6-mode dfps\_custom exact DSI/INTF register values, ABL baseline calibration, and 500 ms watchdog rules\) and scripts/check-baldur-dp.py \(checkPanelModes: 5-mode 165/144/120/90/60 Hz IOAV table, preferred scoring, external DP ID disjointness, and 256B DisplayID 2.0 Type VII EDID round-trip through parseEdidModes\); all 8 host ASan/UBSan suites plus baldur-gpu-rotate.mm host compile passed before TB323FU deployment. See records/2026-12-26-r165.md.
- R164 extends scripts/check-baldur-bt.py \(per-handle BT connection accounting\), scripts/check-baldur-dp.py \(DSC validation\), and scripts/check-baldur-r159.py \(Iris VPU 4.0 HEVC PERSIST/H265D\_MAX\_SLICE/codecAlign\); all 8 host ASan/UBSan suites passed before TB323FU R164f deployment. See records/2026-12-26-r164.md.
- R163 updates scripts/check-baldur-r151.py for 55..120 C monotonic trips \(default 110/115/120 C, max 120/122/124 C\), Battery T3 OPP0, and display-active small-core video-decode unlock; all 8 host ASan/UBSan suites \(check-baldur-r151, r160-dpu-layers, pon, dp, bt, pool, r158, r159\) passed before TB323FU deployment. See records/2026-12-26-r163.md.
- R161 extends scripts/check-baldur-r151.py with 9 ASan/UBSan assertions covering AC/bypass aggressive floors, Battery 65% small-core cap, Prime-first UI floors, FPS-first small\_unlock=1 + 200 ms hold/release, prime\_busy&gt;=850 unlock, 95 C thermal override, custom cap clamping, screen-off clear, and legacy R160 compatibility; check-baldur-r151.py, check-baldur-pon.py, check-baldur-dp.py, and check-baldur-r159.py all passed before TB323FU deployment. See records/2026-12-26-r161.md.
- R159/R160 adds scripts/check-baldur-bt.py, scripts/check-baldur-r159.py \(FairPlay, Iris VPU 4.0 MMU/Bufs/HFI/Session, Camera Phase-1, DP 1.4a DSC 1.2\), and scripts/check-baldur-r160-dpu-layers.py \(10000-scene DPU 4-layer fuzzing, SMMU zone isolation, IOMFB mask 16/16\), and extends check-baldur-dp.py \(17/17 incl. tb-zc-relbuf-split\), check-baldur-pool.py, and check-baldur-r158.py; all 8 host ASan/UBSan sanitizer suites passed before final R160g deployment. See records/2026-12-26-r159.md and records/2026-12-26-r160.md.
- R158 adds scripts/check-baldur-r158.py \(ASan/UBSan tests for BaldurUfsSuperExt4 liblp v10 + ext4 reader and Iris VPU 4.0 Clock/VPU4x/HFI-Gen2\) and extends check-baldur-pon.py \(L11B\_E0 voltage-write blocklist + L1D\_E0 min\_mv\), check-baldur-r151.py \(asleep GPUSS override + SMMU TCR + VFP=0 line guard\), and check-baldur-dp.py \(16/16 incl. B2/B4/0x2200 retry\); all 8 host sanitizer/gate suites passed before deployment. See records/2026-12-25-r158.md.
- R157 extends scripts/check-baldur-r151.py \(full-page 64-bit hash + shown\_slot rejection same\_rej=999; new Test \#6 AUDIO\_GPR\_TEST covering PRM/CODEC\_DMA\_TX3/AR\_OP\_READ and READ\_DONE offset==0\) and scripts/check-baldur-dp.py \(tbExtWaitLatchSeq==0 retirement guard\); all 7 host sanitizer/gate suites passed before TB323FU deployment. See records/2026-12-25-r157.md.
- R156 extends scripts/check-baldur-dp.py \(deferred zero-copy relbuf\), scripts/check-baldur-pool.py \(VM16K page geometry\), and scripts/check-baldur-r151.py \(AW88461 v0.0.0.1 64-byte + v1.0.0.0 96-byte ACF parsing\), and passes check-code-signing-granules.py \(8 compiled gate cases\) plus all 6 sanitizer suites \(incl. TSan\). See records/2026-12-25-r156.md.
- R155 extends scripts/check-baldur-r151.py with Test \#6 \(4-slot LRU external zero-copy IOVA cache and 50000-event state machine fuzzing\); all 6 host sanitizer suites \(incl. TSan\) passed before Y700 deployment. See records/2026-12-25-r155.md.
- R154 extends scripts/check-baldur-pool.py \(16384 BOs / 16385 extents, 39-bit 48-client windows, 36-bit rollback; passed ASan/UBSan + TSan\) and scripts/check-baldur-r151.py \(95/98/101 C CPU/GPU + CPU-proxy smoothing + 70 C override, DDR 95/92 C, DPU13 SMMU/cursor/50000-event 3-buffer flip fuzzing; passed ASan/UBSan\). See records/2026-12-25-r154.md.
- R153 extends scripts/check-baldur-pool.py \(8192 slots / 8193 extents, owned\_paged lifecycle, concurrent BoCpuUnmap map\_pins race, paged TLB quarantine; passed ASan/UBSan + TSan\) and scripts/check-baldur-dp.py \(15/15 ASan/UBSan incl. checkLatchSleep 64-bit math, wrap-retry cap, modeset rollback\). See records/2026-12-25-r153.md.
- R151 extends baldur-frame-report.py \(separating scanout\_latch\_hz and content\_fps, stage budgets, Phase-0 VSync jitter, --compare-abba gating, and legacy/R151 ext\_waits parsing\) and adds host ASan/UBSan suites check-baldur-r151.py \(4/4 pass\), check-baldur-pon.py \(pass\), and check-baldur-frame-report.py \(8/8 pass\). Host-verified only. See records/2026-12-25-r151.md.
- Local macOS 27.3 \(26C5035r\) boot image 4be16839ccac55da logged APFS, launchd, NT36536 probe rc=0 and DWC3 ready before ESR 0x96000010. The visible caller identifies the panic path. The offending instruction remains unknown.
- The local panic image had early CDC disabled while the USB host worker remained enabled. These are separate controls.
- The later local boot image 9103401debbc2dad returned to Fastboot before the UniXNU menu. This result provides no evidence about kernel driver behavior.
- R35 reports manifest coverage in groups of 500 GPU submissions and samples the queue before rotation. Display intervals count swaps independently. A matching pending write candidate alone cannot establish a dropped frame.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result. Firmware and kernel logs are captured from first boot.

### Current limits {#diagnostics-limits}

- These observations refer to local images by SHA-256 prefix. They lack a clean matching source commit and a full public capture, so no device-verified status is assigned.
- The macOS early console showed ESR 0x96000010 after DWC3 ready. The old panic caller identified the exception handler only. The new saved PC and LR report has not been tested on a device.

### Next action {#diagnostics-next_action}

- If a platform abort recurs, capture PC, LR, ESR and FAR on a verbose boot and resolve them against that exact kernel.

### Evidence {#diagnostics-evidence}

- `source`: [Provides the board early console.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/package/BaldurEarlyConsole/baldur_early_console.c)
- `source`: [Collects baseline Android device information.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/scripts/probe-device.sh)
- `source`: [Reports saved PC and LR alongside ESR and FAR in the macOS platform error handler.](https://github.com/PiPiGaui/UniXNU-baldur/blob/1e6e12ea9a7d23b1be211c584243c379f7227b6f/patches/xnu/core/0016-baldur-platform-abort-pc.patch)

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- TB323FU is a Wi-Fi tablet with no SIM in the test configuration.

### Configuration {#cellular-configuration}

- No baseband component is selected in board.toml components.include. The modem region 0x8aa00000 seen in the stock /memory map belongs to the SoC firmware layout and is not used by this port.

### Procedure {#cellular-procedure}

- Check the model before selecting radio components.

### Development findings {#cellular-findings}

- The stock firmware still reserves modem-related carve-outs \(mpss\_region 0x8aa00000, q6\_mpss\_dtb\). Keep these firmware regions reserved.

### Completion criteria {#cellular-completion}

- The Wi-Fi variant needs no cellular service.

### Current limits {#cellular-limits}

- No modem firmware extraction, QRTR/QMI, SIM or data session work is planned for TB323FU.

### Next action {#cellular-next_action}

- No cellular bring-up is planned for this model.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

</div>
