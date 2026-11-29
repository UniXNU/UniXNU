# AdrenoMetal

::: warning LLM-Docs 进度与 PR 同步要求
修改 `AdrenoMetal` 或提交 GPU 相关 PR 前，先查阅 [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) 中的当前进度、启动参数、已知边界和历史结论。提交 GPU 相关 PR 时必须按 [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md) 同步更新 `UniXNU/LLM-Docs` 并在两个 PR 中互链。
:::

启用 `diag=1` 时，编码批次结束记录（类型 14、阶段 3）的 `d` 字段保存编码线程使用的 CPU 微秒数。将它与配对开始、结束记录的实际耗时比较，可区分计算与等待。`TUC` 行记录 Turnip BO 缓存的查询、命中、插入、淘汰和完整清空次数。

AdrenoMetal 通过 `MTLAddDevice` 发布 Metal 设备。metal2vulkan 将 AIR 翻译为 SPIR-V，Turnip 完成编译，并向 [Adreno740](/zh/drivers/adreno740) 提交任务。固件、电源投票和显示集成由设备仓库提供。

## development runtime 接入

AdrenoMetal 基于 `UniXNU/metal2vulkan` 仓库的 `development` 分支构建，源码版本和校验值记录在 `scripts/data/gpu-metal-vulkan-inputs.json`。UniXNU 的 runtime 与翻译器改动直接维护在该 fork 中，`drivers/AdrenoMetal/bridge/patches` 不再携带补丁文件。

```sh
python3 scripts/check-metal2vulkan-pin.py --latest
python3 scripts/build-adreno-metal-bridge.py --target macos27 --check-only
```

目标检查验证 arm64e 类型接口，不链接插件或组装镜像。

memoryless 纹理使用池化私有存储；双平面 YCbCr IOSurface 通过 compute 转换并按 seed 变化刷新；已支持只读 no-copy 主机内存缓冲导入、基于主机内存导入的零拷贝原位线性纹理（启用 `VK_EXT_attachment_feedback_loop_layout`），以及 cubic sampler 到线性采样的回退。tile 管线、扩展范围转换和需要外部 stage helper 的内核仍未接入，会返回错误。runtime v2 未提供资源重叠查询接口，前端保留保守的依赖等待。

完成图像由原生显示驱动提交。runtime 使用显式的非呈现实例接口，不要求 surface 和 swapchain 扩展，其余渲染与内存校验保留。DEBUG 的设备初始化失败原因写入 stderr 和 `timing.log`。

## 渲染和接口

| 项目 | 当前行为 |
| --- | --- |
| MSAA 策略 | 所有客户端的纹理、管线和渲染通道默认使用单采样。resolve 目标接收渲染结果，load 和 store-and-resolve 保留源内容。`NATIVE_METAL_SINGLE_SAMPLE=0` 让进程保留请求的采样数，`1` 强制单采样。 |
| 间接资源 | 单个和批量 `useResource`、`useHeap` 声明将资源保留到 GPU 完成。计算和渲染屏障使用 runtime 的依赖跟踪。 |
| 原生显示 | IOSurface 写入在最后一次驱动提交后通知已调度，显示 fence 快照因此包含当前帧；通知无需等待 GPU 执行完成。 |
| Heap 资源 | buffer 和 texture 的 `makeAliasable` 归还 heap 区间。 |
| 纹理布局 | 前端保留 `allowGPUOptimizedContents` 元数据，runtime v2 未提供独立的布局策略选项。 |
| 纹理通道 | 纹理描述符和 view 保留全部四个 swizzle，包括显式零和一。 |
| 复制和光栅状态 | blit 覆盖指定 mip 和 slice 范围。viewport、scissor 传递完整数组，最多 16 项。 |
| 压缩纹理输入 | 长度为零的 no-copy 压缩纹理按 DroidVM 布局推导大小，使用结束后调用所有者的 deallocator。 |
| 源码编译 | `mathMode` 选择 safe、relaxed 或 fast 算术模式，`mathFloatingPointFunctions` 独立选择 fast 或 precise FP32 函数。旧版选项对象使用 `fastMathEnabled`。 |
| 函数 | 函数常量字典提供名称、索引和类型。函数及计算管线的完成回调返回结果。`specializedName` 用作导出名称，源码查找保留原函数名。 |
| 常量表 | 超过 4 KiB 的动态索引常量表使用共享常量存储。常量指针转换和 GEP 表达式保留偏移。 |
| 内存统计 | 设备用量统计池、独立和导入分配。纹理大小来自实际 backing allocation。建议工作集为 RAM / 4，上限 2 GiB。 |
| 队列容量 | `newCommandQueueWithMaxCommandBufferCount:` 使用 runtime 的未完成缓冲数量限制。未提交缓冲销毁时释放名额，已提交缓冲在完成回调返回后释放名额。 |

渲染通道编码失败时仍返回 encoder，通过 command buffer 报错，支持缓存 encoder 方法的调用方。

Uniform 着色器数组覆盖对齐后的设备 uniform 范围上限，容纳 binding 在共享 descriptor 范围内的剩余偏移。编译器缓存标识包含数组布局语义。

小缓冲共享 64 KiB 分配块，放置偏移按 256 字节对齐。GPU 使用期间保留放置区间。runtime 在空闲 250 ms 后释放分配，每类内存最多保留一个 16 MiB 备用分配。可写导入内存保留独立的 Darwin VM 映射，直到 Vulkan 释放导入；调用方重用原地址不会替换仍在使用的导入页面。

## 原生 half 运算

A740 的 half FMA 使用 float32 乘加后转换为 half，正常 half 操作数和结果的误差不超过一个 half ULP。half 除法先将两个操作数按相同的二次幂缩放，使原生除数位于 `[2^-14, 2^14]`：大除数使用 `2^-2`，小除数使用 `2^10`。正常操作数和结果遵循 Vulkan 的 2.5 half ULP 界限，非正规数行为由设备浮点控制决定。

其他适用的 half 运算通过 `RelaxedPrecision` 和 `HalfChainPolicy::AtExits` 使用原生精度。源码枚举的算术清单记录每项运算的 `PrecisionNote`，runtime 策略日志记录实际选用的设备能力。

对所选 core 和 translator 源码运行审计：

```sh
python3 drivers/AdrenoMetal/tools/audit-runtime-fast-paths.py \
  --core /path/to/UniXNU --translator /path/to/metal2vulkan \
  --mesa-source /path/to/mesa --output build/runtime-fast-paths.json
```

报告列出策略默认值、Turnip 选项和所选版本中各算术判断函数的可用状态。`--runtime-policy` 附加设备采集的能力和 runtime 检查结果。

## 缓存和优先级

相同 UID 的客户端在可写时共用账户 home 下的 `Library/Caches/org.unixnu.metal`。沙箱限制写入时使用私有缓存。`NATIVE_METAL_SHARED_CACHE_DIR` 可指定共享目录，空值关闭共享。缓存覆盖 Apple 前端结果、runtime 产物和 Turnip IR3。并发导入使用独立临时文件，管线日志按进程分开。

提交路径由重写后的 runtime 根据设备检查选择。旧版 `metal-flow` 模式选择和 v1 `FL` 计数已不可用。

Turnip 为每个渲染通道选择瓦片内存或系统内存，并发分箱默认打开。`tu-debug=<标志>` 为所有 Metal 进程设置 `TU_DEBUG`：`gmem` 让每个通道都在瓦片内存中渲染，`nocb` 关闭并发分箱。`tum=a` 每八秒在 Turnip 的选择和瓦片内存之间轮换，用于测量。

同一进程的 Metal 逻辑队列共用一个 Vulkan 队列和内核队列。前端汇总存活队列的当前请求，采用其中最高的优先级；队列降级或销毁后撤回提升。getter 返回各队列自身的请求，setter 返回后端是否接受。内核根据任务的 GPU role 选择前台或后台优先级，策略不使用进程名。


## 着色器预编译和诊断

源码与打包：[AdrenoMetal](https://github.com/UniXNU/AdrenoMetal/pull/38)、[UniXNU](https://github.com/UniXNU/UniXNU/pull/271)、[sheng](https://github.com/UniXNU/UniXNU-sheng/pull/107)。

macOS 用户打开 **Shader Cache**，点击“开始”编译系统清单。窗口显示库进度、已编译函数、失败和缺失数量。“停止”会在当前编译结束后停止任务；再次开始时保留成功的 checkpoint 并重试失败条目。工作进程通过管理员授权写入系统共享缓存。关闭窗口后，已启动的任务继续执行。

macOS addon 将 App 安装到 `/Applications/Shader Cache.app`，登录代理在每个 Aqua 会话中向 LaunchServices 注册应用。注册不会启动着色器编译。随 macOS 插件构建：

```sh
python3 scripts/build-adreno-metal-plugin.py --target macos27 --no-replay
```

runtime 构建枚举 OS、SystemOS 和 App 中的 `.metallib`。工作进程根据反射的常量和顶点输入，编译默认计算管线及 BGRA8、RGBA16Float 渲染变体。Apple GPU 机器码归档单独计数。一个库的适用变体全部编译成功后，才写入 `prime-done`；输入缺失或变体被拒绝时，结果为未完成。

状态保存在 `/private/var/tmp/NativeAdrenoMetal.cache/shader-cache.plist`，运行锁为 `shader-cache.lock`，checkpoint 与 `prime.log` 保存在同一目录。checkpoint 包含翻译器和 Turnip 标识。各 Metal 客户端通过 `/Library/GPUBundles/NativeAdrenoMetal.cache` 读取共享缓存。

读取状态或汇总导出的缓存：

```sh
'/Applications/Shader Cache.app/Contents/MacOS/ShaderCache' --status
python3 scripts/analyze-metal-prime.py CAPTURED_CACHE_DIRECTORY
```

iPadOS 的渲染服务在空闲时编译清单，通过 `PR`、`PRb` 和 `PRc` 报告进度。

启用 `diag=1` 后，`MEM2` 记录实时内存计数，`RT2` 记录提交、复制、管线创建、缓存、分配和首次使用等待。旧 runtime-v1 统计接口返回该格式不可用。桥接层环形记录保存 commit 和完成事件，不提供 Vulkan 提交时间戳。release 配置默认关闭详细采样。

使用 `diag=1` 或 `gpu-trace=1` 时，系统缓存还保存有大小限制的 `timing.log`（512 KiB）和 `runtime-policy.log`（64 KiB）。前者记录各 encoder 耗时和至少 8 ms 的 command buffer，后者记录实际设备策略、浮点控制能力和 runtime 路径检查。sheng 的诊断导出包含这两个文件。

导入的 surface 和带行间距的纹理，在设备检查接受其布局与用途后使用 runtime 的原位路径。提交合并与队列共享根据设备支持的能力和提交检查结果选择。空闲资源清理线程等待下一次过期时间。

## 性能验收

固定场景、显示模式、电量范围和温度范围，在采集中记录源码版本和窗口状态。性能目标按以下条件验收：

| 范围 | 目标 |
| --- | --- |
| 着色器覆盖 | 本次启动的全系统 pass 显示完成，全部适用库成功，失败和缺失条目均为零。预热后的场景没有新增编译 miss。 |
| Fast path | 每个策略字段都有设备能力判断记录，支持的原生近似运算保留其精度语义。 |
| 帧间隔 | 持续动画期间，显示间隔的第 99 百分位不超过一个扫描周期，允许时间戳分辨率误差。120 Hz 对应 8.333 ms。 |
| 调度 | GPU 任务就绪后，可消除的调度延迟第 99 百分位不超过 0.25 ms。更长的区间都有标明依赖或瓶颈的 trace。 |
| 硬件吞吐 | 独立算术和带宽探测在相同格式、精度、时钟和温度下，达到本机校准原生吞吐的至少 95%。 |
| 正确性 | 场景完成、输出一致、GPU 故障和恢复次数为零、客户端崩溃次数为零。 |

CPU 和 GPU 时长各自在其时钟域内比较，合并时间戳前先校准。保留每项未达目标的采集结果，据此确定下一项修改。

## 构建和检查

在解析后的 iOS 27 目标构建树中执行：

```sh
python3 scripts/build-turnip-darwin.py --target ios27
python3 scripts/build-adreno-metal-plugin.py --target ios27
python3 scripts/check-native-metal-frontend-host.py
```

正常构建使用固定的 `UniXNU/metal2vulkan` 源码与登记的 Turnip 补丁，并开启 Mesa 磁盘 shader cache。主机检查程序包含渲染像素、resolve、资源回收、swizzle、复制、回调、队列容量及优先级汇总用例。macOS 27.3 端到端渲染、零拷贝原位线性纹理和无 SMMU/GPU 故障运行已在 `sheng` 上通过实机验证。

设备输入和打包方式见 [GPU 适配流程](/zh/porting/gpu)。

帧诊断保留分配、命令、完成处理及 GPU、显示时间线，像素抓取关闭。使用方法见 [GPU 帧诊断](/zh/porting/gpu-diagnostics)。

启用 `gpu-trace=1` 后，内核事件 65 记录 `iconservicesagent` 获取的 Metal 设备和创建的命令队列。对于含绘制或计算任务的命令缓冲区，最多记录八条 `metal-work`，包含完成状态、绘制次数和计算派发次数。

`wallpaper-freeze=1` 用于隔离壁纸渲染。名字包含 Poster 的渲染进程首次成功绘制并保存至少 200 万像素的 IOSurface 后，保留该输出，拦下后续 command buffer 的 runtime 提交。被拦下的缓冲保持已 commit、未调度状态，继续持有资源和队列名额；此前已提交的工作正常完成。PosterBoard、backboardd 和其他客户端继续提交。此模式默认关闭。

细分延迟记录标出慢编码调用、回调入口地址和资源析构耗时。内核对渲染、编码和完成线程的采样关联上游等待。

`python3 scripts/package-metal-bridge.py OUTPUT.tar.zst --target macos27` 将当前静态库、构建标识和组件源码打包，供 CI 复用。

Darwin后端依据`NativeAdrenoParamsOwnedCoherent`枚举cached/coherent内存，与CPU映射模式保持一致。校准时间戳在原生GMU时钟探测成功后启用。DEBUG日志记录内存和时钟能力来源。本地一致性内存测试配置需要`gpu-owned-coherent=1`，渲染仍待实机验证。

Genshin兼容修复包含未提交FIFO预留清理、压缩采样资产用途及分离D32／S8附件。运行时按每个aspect复制深度／模板快照；主机回归检查原始平面、绘制、采样与提前释放。Uke集成镜像已通过用户大世界验收；上游移植使用独立构建记录。

深度／模板复制按Load／Store、aspect与舍入区域裁剪，同命令缓冲内连续pass保留组合图像；其他编码器、事件与commit前物化。原生feedback保留为独立opt-in比较；宿主固定负载的复制数字与Uke帧时间分别报告。

共用D32S8存储在上游草稿中默认关闭，通过m2v-ds-shared=1或值型标记显式启用。首次配对、公开视图、跨提交、换搭档回退与普通组合附件的逐像素对照保留。

原生分离DS私有接口保持opt-in；草稿包含Turnip原型补丁和入口契约测试。该补丁尚需在上游Mesa补丁基线上重放并重新资格，故未加入默认compiler patch列表。无私有接口时运行时保留兼容回退。普通设备创建不自动运行GPU自检。
