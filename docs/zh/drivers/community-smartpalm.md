# SmartPalm（社区）

[SmartPalm](https://github.com/Frederic711/SmartPalm) 是由
[Frederic711](https://github.com/Frederic711) 维护的 C++17 头文件组件。
它比较指尖和附近手掌各自的位移，只复核驱动**尚未上报**的可疑触点。
普通手指和明确的掌触仍由驱动按原有逻辑处理。

## 运行主机检查

准备 Git、CMake 3.16 或更新版本及 C++17 编译器。从空目录检出
`components.toml` 指定的版本：

```sh
git clone --no-checkout https://github.com/Frederic711/SmartPalm.git
cd SmartPalm
git checkout --detach dec46efcaa946b35187ade2acf3cb52ab5b74e87
cmake -S . -B build
cmake --build build --parallel
(cd build && ctest --output-on-failure)
```

预期候选判定、移动和对照三项测试均通过。
[可选的双驱动回放](https://github.com/Frederic711/SmartPalm/tree/dec46efcaa946b35187ade2acf3cb52ab5b74e87/ports/host)
还需要 C 编译器和两份外部源码。两组合成输入中，独立滑动均在确定起点后输出 7 次相对移动，
调整握姿均没有产生移动。Novatek 回放从内部区域标签估算掌心位置，公开的
`nvt_contact` 不提供掌心坐标。这些是主机检查，不是设备验证结果。

## 接入设备

1. 需要有稳定标识的实测触点、当前手掌轨迹或近期掌触记录，以及独立的相对移动通道。
   若当前有手掌但无法匹配轨迹，应标为尚未匹配，不能当作历史记录。按具体设备校准距离和时间参数。
2. 将 `SmartPalm` 加入设备配置的完整[组件列表](/zh/reference/components)，
   在主仓库运行 `./unixnu status --json` 核对选择。板级构建需要把组装树中的
   `drivers/SmartPalm/include` 加入头文件搜索路径，并包含 `<smartpalm/motion.hpp>`。
   该嵌入式组件不生成独立归档，也不会自行启用。
3. 每个候选触点使用一个 `smartpalm::MotionContact`。触点和输入目标的标识都要能区分每次复用。
   以确认时的位置为起点，只转发后续位移。恢复的触点不得参与点击或拖移识别。
   抬手、跟踪丢失、明确拒绝或目标变化时结束。结束移动不等于释放鼠标按键。

回到[掌旁滑动对照检查](/zh/porting/input#near-palm)，按屏幕方向分别记录真机结果。
