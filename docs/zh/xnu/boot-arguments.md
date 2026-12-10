# 启动参数

## 应用启动参数 {#apply-arguments}

有效命令行依次合并板级配置的 `[payload] kernel_args`、`unixnu.local.toml` 的 `[build] kernel_args` 和 `--kernel-arg`。后面的来源覆盖同名参数。负载构建器将结果写入 `EFI/UniXNU/unixnu.toml` 中 XNU 启动项的 `args`。UniXNU 将选中的启动项交给 DarwinBoot，DarwinBoot 在启动时将命令行复制到 XNU 的 `boot_args.CommandLine`。内核配置开关由 `./unixnu kernel` 编译。

保存[本地构建参数](/zh/reference/configuration#local-build-inputs)后运行：

```sh
./unixnu payload --kernel-arg serial=3 --kernel-arg debug=0x14e
./unixnu bootimg
jq -r .kernel_args out/<device>/<os_profile>/<config>/payload/payload.json
mtype -i out/<device>/<os_profile>/<config>/payload/payload.img ::/EFI/UniXNU/unixnu.toml
```

启动新生成的 `boot/boot.img`。`bootimg` 将当前负载复制进该文件，打包后修改负载需要再次运行 `bootimg`。指定 `--ramdisk FILE` 时使用该文件中的配置。检查选中的 XNU 启动项及追加的 `confirm_args`。多个卷包含 `unixnu.toml` 时，先检查启动管理器所在卷的配置。

负载命令输出 `kernel args:`，DarwinBoot 在交接前输出 `DARWINBOOT: command line:`。两者不同时检查所选卷和启动项；两者相同但行为未变时，检查内核或所选驱动是否实现该参数。绿色交接条的检查步骤见[早期启动诊断](/zh/guide/debugging#green-bar)。

## 格式

参数匹配：

```
[A-Za-z0-9_.-]+(=[A-Za-z0-9_.,-]+)?
```

合并后的行最多 1000 字节。DarwinBoot 把它复制到 1024 字节缓冲区。

```sh
./unixnu build payload --kernel-arg serial=3 --kernel-arg debug=0x14e
```

## 常用参数

| 参数 | 用途 |
| --- | --- |
| `-v` | 详细内核输出 |
| `serial=3` | 选择串口控制台 |
| `debug=0x14e` | 调试输出掩码 |
| `kextlog=0xfff` | kext 详细日志 |
| `-apfs_shared_datavolume` | 使用 APFS 共享 Data 卷 |
| `-no_slto_panic` | 关闭 SLTO panic |
| `kt_fixed_zones=<n>` | 固定 kernel trace zone 数量 |
| `boot-progress=<n>` | 选择启动进度显示级别 |
| `cs_debug=<mask>` | 代码签名调试输出 |
| `amfi_get_out_of_my_way=1` | 关闭 AMFI 强制执行 |
| `pmap_debug=<mask>` | pmap 调试输出 |
| `zlog=<name>` | 选择 zone 日志 |

`amfi_get_out_of_my_way=1` 只用于诊断启动，它会改变安全策略。

## 平台参数

| 参数 | 用途 |
| --- | --- |
| `platform-stage=<n>` | 在平台专家固定阶段停住 |
| `pmgr=<n>` | 选择板级 PMGR 集成 |
| `native-ufs-root=1` | 使用原生 UFS 根路径 |
| `native-ufs-stats-delay=<n>` | 延迟 UFS 统计读取 |
| `armcpu-diagnostics=1` | 打印 CPU 和中断状态 |
| `armcpu-spi-ipi=1` | 使用 SPI 路径发送核间中断 |
| `smp=1` | 启动 secondary CPU |
| `cpufreq=<n>` | 选择 CPU 频率路径 |
| `touch=<n>` | 运行触控探针阶段 |
| `touch-hz=<n>` | 选择触控 SPI 时钟 |
| `touch-mode=<n>` | 强制触控 SPI 模式 |
| `touch-hid=1` | 把触控点发布到 HID |
| `aks=1` | 启用 AKS 路径 |
| `aks-sls=<n>` | 选择上报的锁定状态；3 表示无密码 |
| `usb=<n>` | 运行 QcomDwc3；2 增加寄存器采样，3 另外让总线断开重连一次 |
| `usb-host=<s>` | 延时后强制进入 USB 主机模式 |
| `usb-back=<s>` | 强制主机模式持续该时间后，回到线缆决定的角色 |
| `gpu-power=<n>` | 选择 GPU 电源序列 |
| `gpu-metal=1` | 启用 Metal 路径 |
| `gpu-addon=1` | 挂载 GPU addon 内容 |
| `data-persist=<n>` | 1 只验证 Data store 窗口，2 打开写窗口 |
| `data-reset=<n>` | 1 丢弃 Data overlay，2 同时要求 Setup |
| `log-reserve=<mib>` | userdata 末尾为诊断日志和导出区保留的空间，默认 1024 |
| `data-fua=1` | Data store 改为直写（每次写入带 FUA），不使用回写 |
| `ufs-bench=1` | 在启动继续之前运行 UFS 读取基准，结果写入日志，然后重启回 fastboot |
| `disable-watchdogd=1` | 停止 watchdog daemon |
| `disable-jobs=<list>` | 跳过指定 launch job |
| `offline-legacy-*=1` | 启用 legacy 显示和输入探针 |
| `offline-owner-root-check=1` | 启动 verified root 检查 |
| `offline-owner-root-audit=1` | 启用根绑定审计 |
| `offline-apfs-load=1` | 在离线检查点加载 APFS |
| `offline-mobile-graphics-*=1` | 启用 mobile graphics 探针 |
| `boot-ui-focus=<name>` | 选择启动 UI trace 的进程 |

上表包含板级参数。设备使用的集合以设备页面和板级文件为准。

## GPU 驱动参数（Adreno740） {#gpu-driver-arguments}

以下内核参数由 `Adreno740` 解析，在下次引导生效。缓存维护与分环调度机制见 [Adreno740](/zh/drivers/adreno740)。

| 参数 | 默认值 | 回退 / 禁用 | 解析位置 | 用途 |
| --- | --- | --- | --- | --- |
| `gpu-preempt=0..2` | `0`（板级可设 `2`） | `0` | `NativeAdrenoSubmit.cpp` | 选择抢占分环模式：`0` 为单环，`1` 仅将低/后台请求送入 ring 1，`2` 将普通及更低优先级请求送入 ring 1 |
| `gpu-preempt-min-slice-us=<n>` | `1200`（范围 `0..4000`） | `0` | `NativeAdrenoSubmit.cpp` | 设置 ring 0 无排队作业时 ring 1 的最小执行时间片（微秒）；设 `0` 恢复 ring 0 立即抢占 |
| `gpu-impw-seed-skip=0..2` | `2`（非法值回落 `2`） | `1` 或 `0` | `NativeAdrenoVm.cpp` | 控制已导入表面提交期 CPU 缓存清理跳过策略（需匹配 `cpu_tag` 与页范围，完成期 `dc civac` 始终保留）：`0` 关闭，`1` 仅跳过合格只读条目，`2` 扩展到合格写入条目 |
| `gpu-import-rw-coherent=0\|1` | `1`（开启） | `0` | `NativeAdrenoUserClient.cpp` | 允许非合成器客户端为通过资格校验的 RW 导入表面请求 WB-IS 一致性映射（排除合成器扫描输出与 `ownerUncached` 表面） |
| `gpu-maint-scoped=0\|1` | `1`（开启） | `0` | `NativeAdrenoVm.cpp` | 仅对提交清单中引用的导入表面做局部缓存维护；设 `0` 回退全表维护 |
| `gpu-maint-all=0\|1` | `0`（关闭） | `0` | `NativeAdrenoVm.cpp` | 强制全表缓存维护，并同时禁用 `gpu-maint-scoped` 与 `gpu-impw-seed-skip` |
| `gpu-status-page=0\|1` | `1`（开启） | `0` | `NativeAdrenoUserClient.cpp` | 启用只读共享 fence 状态页；设 `0` 回退 `GetStatus` 陷入 |
| `gpu-fence-wake=0\|1` | `1`（开启） | `0` | `NativeAdrenoSubmit.cpp` | 由 GPU 完成中断唤醒 fence 等待者；设 `0` 改为定时轮询 |
| `gpu-pool=0\|1` | `1`（开启） | `0` | `NativeAdrenoMemory.cpp` | 启用内核 GPU 内存池复用；设 `0` 关闭复用 |

## 异构 CPU 调度参数（SM8550） {#cpu-scheduling-arguments}

以下参数由 SM8550 板级调度补丁（`patches/xnu-12377/sheng-edge-prime-cpu.patch`）与 `CpuFreqProbe.cpp` 解析。所有规则均让位于实时线程（`sched_pri >= BASEPRI_RTQUEUES`），且仅在存在活跃 GPU 渲染租约（250 ms）时启用渲染隔离。

| 参数 | 默认值 | 回退 / 禁用 | 解析位置 | 用途 |
| --- | --- | --- | --- | --- |
| `edge-prime-cpu=<cpu>` | `7` | `-1` | `sheng-edge-prime-cpu.patch` | 通过私有 `bound_runq` 将活跃 GPU 渲染线程保留在主核（CPU 7，Cortex-X3），并在活跃渲染期间将 `WindowServer` 导流至 A715（CPU 3、4） |
| `edge-gpu-render-boost=0\|1` | `1`（开启） | `0` | `sheng-edge-prime-cpu.patch` | 启用 250 ms GPU 渲染租约、主核保留与活跃 GPU 渲染线程的 `DF`/`FG` 交互分下限 |
| `edge-ep-bg-keep=0\|1` | `1`（开启） | `0` | `sheng-edge-prime-cpu.patch` | 活跃 GPU 渲染期间将偏好小核的 `UT`/`BG` 后台线程保留在 A510，避免迁移到 Gold 核 |
| `edge-gold-spill-e=0\|1` | `1`（开启） | `0` | `sheng-edge-prime-cpu.patch` | 在 Gold 降推荐生效且 Gold 核过载时，允许普通（`role == 0`）任务向空闲 A510 溢流 |
| `edge-gold-lmh-shed=0..3` | `1`（超过 `3` 钳位到 `3`） | `0` | `CpuFreqProbe.cpp`、`ThermalPolicy.h` | 活跃 GPU 渲染、主核忙度不少于 50% 且出现主核 LMh 限频或至少 3 颗 Gold 核高负载时降低 A710 推荐度：`0` 禁用（`0xFF`），`1` 固定停放 CPU 6（`0xBF`），`2` 固定停放 CPU 5 与 6（`0x9F`），`3` 在 `0xBF` 与 `0x9F` 之间自适应；热压等级达到 3 及以上时立即恢复 `0xFF` |
| `edge-pe-spill=0\|1` | `0`（关闭） | `0` | `zzzzzzzzzzz-sheng-edge-matrix.patch` | 在双集群 Edge 矩阵中启用 P/E 集群溢出调度 |

## CPU 与 GPU 调频及温控参数（SM8550） {#dvfs-thermal-arguments}

在 SM8550-AB 上，`GpuPowerProbe.cpp` 的有效 GPU OPP 档位 `1..8` 对应 `220, 295, 348, 401, 475, 550, 615, 680 MHz`。

| 参数 | 默认值 | 回退 / 禁用 | 解析位置 | 用途 |
| --- | --- | --- | --- | --- |
| `cpufreq-thermal-legacy=0\|1` | `0`（关闭） | `1` | `CpuFreqProbe.cpp` | 切回旧版 `over_any` 75% / 50% 温控路径，并禁用新版分域退频与 Gold 停核逻辑 |
| `cpufreq-e-shed=0\|1` | `1`（开启） | `0` | `CpuFreqProbe.cpp` | 启用 E 核优先温控退频（不低于 `768 MHz`）及渲染/停核且主核忙度不少于 50% 时的 `d0` 效率拐点封顶（`1344`、`1017.6`、`902.4 MHz`） |
| `cpufreq-prime-frame-pct=<0..100>` | `100` | `60` | `CpuFreqProbe.cpp` | 设置活跃 GPU 渲染期内主核域（`d2`）的非 Turbo 帧期频率下限百分比 |
| `cpufreq-d1-lmh-cap=<mhz>` | 省略（`2323200 kHz`） | `0` | `CpuFreqProbe.cpp` | 在共享 `VDD_APC1` 且 `d2` 忙度不少于 50% 时施加 `d1` 协同防过压上限（`2323.2`、`2188.8`、`2054.4 MHz`）以保护主核频率（显式非零值钳位至 `2188..2803` MHz，设 `0` 禁用） |
| `cpufreq-d2-shed-turbo=0\|1` | `0`（关闭） | `0` | `CpuFreqProbe.cpp` | 实验开关：允许在 Gold 停核生效且 `d2` 未触发限频时尝试投 `3187.2 MHz` Turbo |
| `gpu-dcvs-min=<1..8>` | `3`（`348 MHz`） | 按需设档位（如 `8` 对应 `680 MHz`） | `GpuPowerProbe.cpp` | 设置最低 GPU OPP 档位（仍受当前温控上限约束） |
| `gpu-dcvs-active-min=<1..8>` | `3`（`348 MHz`） | `6`（`550 MHz`） | `GpuPowerProbe.cpp` | 设置活跃负载期的最低 GPU OPP 档位（实际下限取 `max(floor, activeMin)`） |
| `gpu-dcvs-display-top=0\|1` | `0`（关闭） | `1` | `GpuPowerProbe.cpp` | 设为 `1` 时，在 GPU 忙度不少于 3% 且距上次显示活动不超过 250 ms 时请求最高档（`680 MHz`） |
| `gpu-dcvs-thermal=0\|1` | `1`（开启） | `0` | `GpuPowerProbe.cpp` | 启用 GPU 渐进温控上限（`88`、`92`、`96 C` 配 `2 C` 迟滞分别限至 7、6、4 档，叠加 `TRAPPING` 4 档），在楼层、触控和唤醒投票之后强制执行（即使设 `0` 仍保留 `SLEEPING` 1 档保护） |
| `gpu-dcvs-span=<1..8>` | `3`（每窗口名义 16 ms） | `1` | `GpuPowerProbe.cpp` | 设置 GPU 负载估计与升降档判断汇总的采样窗口数量 |

## NativeMetal 进程环境变量 {#nativemetal-env-vars}

以下环境变量由 `UniXNU/NativeMetal` 按进程读取，并在首次初始化时缓存。

| 环境变量 | 默认行为 | 覆盖 / 回退方式 | 解析位置 | 用途 |
| --- | --- | --- | --- | --- |
| `NM_V2_COHERENT_CLIENT_IOSURFACE` | 非合成器进程默认开启 | 设为 `0`、`false`、`FALSE`、`off` 或 `OFF` 关闭 | `rust/backend-xnu-adreno/src/lib.rs` | 当内核通告 `IMPORT_RW_COHERENT` 时，允许非合成器客户端外部 IOSurface 请求 WB-IS 一致性 RW 导入（`WindowServer` 与 `backboardd` 始终关闭） |
| `NM_V2_SKIP_WC_IMPORT_MAINT` | 默认开启 | 设为 `0`、`false`、`FALSE`、`off` 或 `OFF` 关闭 | `rust/backend-xnu-adreno/src/lib.rs` | 通过内核 `NativeAdrenoMapFlagRequireUncached` 探测已验证的 WC/NC 导入并跳过冗余提交侧用户态 `dc cvac` |
| `NM_V2_GL_ASYNC_COMMIT` | 默认关闭（合格 GL CB 内联提交） | 首字符为 `'1'` 时恢复异步提交 | `objc/NativeAdrenoMetalV2/NativeAdrenoMetalV2.mm` | 控制合格 OpenGL 命令缓冲是否内联提交（包含等待、分段或 shadow 工作的命令缓冲仍回退 `_submitQueue`） |
| `NM_V2_GCD_COMPLETION` | 默认关闭（非 RT 专用执行器） | 首字符为 `'1'` 时回退 GCD `_completionQueue` | `objc/NativeAdrenoMetalV2/NativeAdrenoMetalV2.mm` | 控制非实时命令队列的完成回调派发路径 |
| `NM_V2_ZERO_FULL_DESC_SLICE` | 默认关闭（选择性清零） | 非空且首字符不为 `'0'` 的值（例如 `'1'`）启用整段清零 | `objc/NativeAdrenoMetalV2/NativeAdrenoMetalV2.mm` | 开启后每个渲染通道恢复整段描述符切片清零，而不是仅清零活跃槽位 |

## macOS AirDrop 与 AirPlay 参数 {#macos-airdrop-airplay-arguments}

以下参数与运行时开关用于在无 Apple SEP / AVE 硬件的板卡上控制 macOS 27 AirDrop（`awdl0` / `rapportd`）与 AirPlay 镜像兼容行为。

| 参数 | 默认值 | 回退 / 禁用 | 解析位置 | 用途 |
| --- | --- | --- | --- | --- |
| `awdl=0\|1` | `0`（关闭） | `0` | `macos-droidvm-k27-parity.patch` | 当未显式覆盖 `deny-exec` 时，将 `/usr/libexec/wifip2pd` 从默认禁用列表豁免，供板级 AWDL 驱动配合 `wifip2pd` 运行 |
| `airdrop-compat=0\|1` | `1`（macOS 默认开启） | `0`（或 `defaults write com.apple.rapport UnixnuAirdropCompatDisabled -bool true`） | `macos-airdrop-compat-inject.patch` | 向 `/usr/libexec/rapportd`（`com.apple.rapportd`）注入 `/usr/lib/libunixnu_airdrop_compat.dylib`，在 nearby IDS 未注册时打通同 Apple ID 隔空投送配对 |

对于 AirPlay 镜像，`scripts/build-boot-runtime.py` 默认在 macOS 运行时附加包中写入 `/Library/Preferences/com.apple.airplay.plist` 与 `com.apple.coremedia.plist`（构建侧可设 `airplay_sw_encoder=false` 关闭），以选择经典 TCP 4:2:0 软编码发送与 4:2:0 接收路径，避开 Apple AVE 硬件编码与 4:4:4 HEVC。

## 新增参数

1. 把默认值加入 `[payload] kernel_args`。
2. 用 `--kernel-arg` 加入一次性取值。
3. 内核中用 `PE_parse_boot_argn` 读取：

```c
unsigned stage = 0;
if (PE_parse_boot_argn("my-driver-stage", &stage, sizeof(stage))) {
  ...
}
```

4. 在设备页面记录该参数。

## 调试

| 需求 | 参数 |
| --- | --- |
| 早期内核输出 | `-v serial=3 debug=0x14e` |
| kext 加载细节 | `kextlog=0xfff` |
| 启动进度 | `boot-progress=2` |
| 平台停点 | `platform-stage=<n>` |
| 存储细节 | `native-ufs-root=1 native-ufs-stats-delay=30` |
| 显示细节 | `offline-legacy-gop=1 offline-legacy-phase=<n>` |
| 代码签名细节 | `cs_debug=<mask>` |

panic 日志记录最后的内核输出。设置 `XNU_DT_PANIC_REGION` 时，内嵌 panic 区域从设备树读取。

## 下一步

- [故障排查](/zh/reference/troubleshooting)
- [启动镜像](/zh/guide/boot)
- [调试与日志](/zh/guide/debugging)
- [设备](/zh/devices/)
