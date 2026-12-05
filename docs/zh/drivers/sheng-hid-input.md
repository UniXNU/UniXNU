# ShengHidInput

先按[适配流程](/zh/porting/input)准备板级输入、修改源码、接入构建并逐步验证。

触控、按键与 IOHIDFamily 的集成。

[源码仓库](https://github.com/UniXNU/ShengHidInput).

实现使用板级触控状态和 IOHIDFamily 2031.120.4 ABI。archive 构建器读取已确认的预链接 candidate 和 ABI 记录，需要板级触控策略与所选 OS ABI。

## 集成

组件目录记录实现范围、硬件与 OS 要求、板级依赖、源码版本、构建阶段、输出和运行时标识符。所选配置按依赖顺序运行构建命令。

```sh
./unixnu build kernel -D /path/to/device
```

[组件目录](/zh/reference/components)

arm64e 的公开源码构建方法及当前链接、运行时限制见[公开源码驱动构建](/zh/porting/migration#source-drivers)。历史 iOS 17 真机结果不代表该路径已通过验证。

## sheng macOS 的小米焦点触控笔 {#sheng-focus-pen}

设备和 ShengHidInput 配套改动支持 macOS 27.3（26C5035r）上的普通
Xiaomi Focus Pen（M80p，BLE HID VID `0x0022`、PID `0x4d80`）。
Novatek SPI 提供坐标、接近状态和倾斜；内核 BLE 接入提供报告 5 的
`0..8191` 压力及报告 2 按键状态。其他代际触控笔需要独立核对
VID/PID、报告布局与实机行为。

驱动发布独立 Pen 和接触指针服务。主键拖动时由接触指针拥有桌面
移动，并释放原 Pen 报告，避免 WindowServer 接收冲突移动。显式
零压力、离开范围和超时都会释放接触。用户已确认匹配 fp1 镜像修复
笔尖拖动；该结果不等于所有绘画应用、重连场景及其他型号均已验收。

设备 addon 提供 `Xiaomi Pen.app` 和 root 服务
`org.unixnu.focus-pen`。当前输入路径读取有界内核 BLE 遥测，
不打开全局 IOHIDManager 输入流。应用提供三键动作、滚动与稳定性
设置，并使用板级 `ShengPenState` 快照显示磁吸提示。配对仍由 Apple
bluetoothd 管理；压力输入需要系统实际连接 BLE HID，单独 GATT 连接
不足。参见[蓝牙接线](/zh/porting/bluetooth#sheng-focus-pen)。

配置 `payload.runtime.focus_pen = true` 后，官方 runtime builder 调用
设备 `scripts/build-focus-pen.py`，合入 `bin`、`Applications`、
LaunchDaemon 和 Aqua LaunchAgent，再枚举信任哈希，保留其他 addon
条目并写出 `focus-pen-service.json`。应用随包携带源码和许可证。
此核心改动需要配套设备 builder 与 ShengHidInput 实现。

运行设备的 `scripts/check-pen-addon-host.py --core <核心目录>
--out <空目录>` 可验证实际合并、应用/daemon 签名、启动路径、幂等性
与信任哈希。主机检查不执行配对或安装。
