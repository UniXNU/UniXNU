# Adreno740

::: warning LLM-Docs 进度与 PR 同步要求
修改 `Adreno740` 或提交 GPU 相关 PR 前，先查阅 [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) 中的当前进度、启动参数、已知边界和历史结论。提交 GPU 相关 PR 时必须按 [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md) 同步更新 `UniXNU/LLM-Docs` 并在两个 PR 中互链。
:::

挂起检查在恢复 GPU 前保存 CP 状态，并保留到下一次挂起。`native_adreno_stall_hang` 标识快照所属的挂起。对于地址高 32 位为零的缺页，`native_adreno_stall_fault` 在该任务的 IB1 和最多 512 个引用的 IB2 中搜索地址低位，以及后接零的邻近基址。这些匹配是供检查的候选值，不代表已经解码的地址操作数。新快照会清除上一次搜索结果。

Adreno740 实现 SM8550 上的 A740 内核 GPU 接口，负责内存映射、命令提交、fence 和 CP/GMU 初始化。设备仓库提供固件、电源投票和显示集成。适配入口见 [GPU 适配流程](/zh/porting/gpu)。

## 运行路径

主线路径: `Metal API -> NativeMetal (AIR -> NIR -> IR3 + PM4) -> Adreno740 -> ArmSmmu4K (4 KiB GPU SMMU) -> A740`。

每个客户端拥有独立地址空间和队列编号范围。GPU 通过 [ArmSmmu4K](/zh/drivers/arm-smmu4k) 使用 4 KiB SMMU 页（支持 2 MiB 块与 64 KiB 连续页提升），同时兼容默认 16 KiB CPU 与可选 4 KiB CPU 模式。`NativeAdrenoABI v2` 提供 **Method 21 (`SubmitManifestFlex`)** 直接接收 [NativeMetal](/zh/drivers/native-metal) 的原生 PM4 提交。旧版 `AdrenoMetal` / `metal2vulkan` / Turnip 路径已废弃，不推荐使用。

## 调度

| 请求优先级 | 模式 2 使用的环 |
| --- | --- |
| High（0）、normal-high（4）、real-time（5） | ring 0 |
| Normal（1）、low（2）、background（3）、未指定 | ring 1 |

任务的 GPU role 决定采用前台还是后台请求。ring 0 优先；ring 0 空闲，或 ring 1 最早的任务等待超过 250 ms 时，调度 ring 1。超时等待获得的执行时间片为 2 ms，避免立即来回切环。切换完成后重新检查排队中的高优先级任务。显示端使用两个环共同完成的连续 fence 范围。队列在已有任务完成前保持原来的环，改优先级时仍按提交顺序执行。IB 句柄只标识命令存储，不用于推断资源依赖。客户端队列共用内核 FIFO 顺序，未解析的同步等待生产者提交。

每个环独立记录已排队的上下文和页表。CP 在 `CP_SMMU_TABLE_UPDATE` 后记录实际执行的页表，抢占恢复该快照。切环保存 GMEM，执行性能计数器 SRAM postamble，并保持 GMU keepalive，直到目标环 WPTR 恢复。读指针使用各环自己的 shadow。fence 历史表绕回后，未完成任务仍保留正确的环归属。

参考实现用 `gpu-preempt=2` 启用模式 2。模式 1 仅将 low/background 请求送往 ring 1，模式 0 使用单环。由 CPU 切换页表时也仅使用 ring 0。切环超时为 1 秒。切换失败后停止抢占，恢复流程在 ring 0 重放待执行任务，诊断记录保留失败信息。`gpu-preempt-min-slice-us`（默认 `1200`，范围 `0..4000`）用于设置 ring 0 无排队作业时 ring 1 的最小执行时间片（微秒）。

## 客户端导入一致性与缓存维护

- **可选 WB-IS RW 一致性导入**：当 `gpu-import-rw-coherent=1`（默认）时，非合成器客户端可按标志为符合条件的表面请求 write-back inner-shareable RW 导入（`NativeAdrenoParamsImportRwCoherent = 128`），合成器扫描输出与 `ownerUncached` 表面被排除。
- **已验证 WC 导入探测**：`BoMap` 支持 `NativeAdrenoMapFlagRequireUncached = 1`（`NativeAdrenoParamsImportUncachedProbe = 256`），仅在内核确认导入页为 `ownerUncached` 时返回成功，用户态据此跳过提交期冗余 `dc cvac`。
- **两阶段无锁完成退休**：完成期 `dc civac` 在释放全局提交锁之后执行，并在执行窗口内阻断并发提交以保证跨 VM 别名安全与单环退休顺序。
- **提交期清理跳过与调度钩子**：`gpu-impw-seed-skip` 默认设为 `2`（匹配 `cpu_tag` 与页范围时跳过合格读/写提交清理，保留完成期维护）。`NativeAdrenoPublish.cpp` 导出 `native_adreno_submit_count()`，并在非合成器提交路径调用弱引用 `sheng_sched_note_gpu_client_thread()` 通知调度器。

完整的内核参数与回退设置见[启动参数](/zh/xnu/boot-arguments#gpu-driver-arguments)。

调度恢复从最早未完成的 fence 开始重放。捕获到 SMMU 故障时，按故障作业策略恢复，并在复位前记录故障。每次失败切换累计一次超时。GPU trace 事件 70 保存恢复 fence、已完成前缀、重放数量、策略标志和 SMMU 寄存器。

## 构建和验证

在解析后的 iOS 27 目标构建树中设置 `UNIXNU_XNU_ARCH=arm64e`、`UNIXNU_IOS_VERSION=27.0` 后执行：

```sh
python3 scripts/build-arm-driver.py Adreno740
python3 scripts/build-adreno740-kits.py
python3 scripts/check-native-adreno-scheduling.py
```

主机调度检查使用软件寄存器模型运行实际 ring、preemption 和 submit 代码，并开启地址及未定义行为检查。覆盖命令包、GMEM、keepalive 顺序、超时、页表快照、优先级分环、FIFO 和 fence 历史表绕回。上机验证项目包括并发客户端、反复切环、像素正确性和帧间隔。

Metal 接口、缓存和插件打包见 [AdrenoMetal](/zh/drivers/adreno-metal)。

帧诊断保留分配、命令、完成处理及 GPU、显示时间线，像素抓取关闭。使用方法见 [GPU 帧诊断](/zh/porting/gpu-diagnostics)。
