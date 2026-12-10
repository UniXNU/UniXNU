# MinimalAppleACM（社区）

面向无 Apple SEP 安全隔区硬件的 UniXNU ARM64 平台的极简软件版 `AppleCredentialManager` IOKit 驱动。用于恢复依赖 `LocalAuthentication` 的图形化高权限授权弹窗（如系统设置「隐私与安全性 → 允许任何来源」），同时将真实密码校验完整保留给 `authd` / `opendirectoryd`（PAM / ShadowHash）。

| 仓库 | 维护者 | 范围 |
| --- | --- | --- |
| [MinimalAppleACM](https://github.com/TongHuaQWQ/MinimalAppleACM) | [TongHuaQWQ](https://github.com/TongHuaQWQ) | 无硬件依赖的软件 `AppleCredentialManager` / `AppleCredentialManagerUserClient` 驱动，通过启动参数 `acm=0\|1\|2\|3` 门控（默认关闭，采用延迟 `OSMetaClass` 注册，零 IORegistry 占用）。 |

## 设计与边界

- **非硬件 SEP**：上下文句柄、每上下文 `8 × 256 B` 数据槽及传输种子仅保存在内核内存中，不提供硬件数据保护、SecureToken 或生物识别。
- **Fail-Closed，不绕过密码校验**：`cmd=0x03`（`VerifyPolicy`）始终返回 `satisfied=0` 与叶节点凭据需求，绝不伪造授权通过；真实密码哈希仍由 `authd` → `authorizationhost` → `opendirectoryd` 校验。
- **已实现命令（`acm=3`）**：`0x16`（特性探测）、`0x24`/`0x34`/`0x01`（创建上下文）、`0x25`/`0x12`（`CreateWithExternalForm`）、`0x02`（删除上下文）、`0x13`（激活）、`0x03`（Fail-Closed `VerifyPolicy`）、`0x04`（`ContainsCredentialTypeEx`）、`0x09`（`RemoveCredentialsByType`）、`0x28`（`SetData`，`len=0` 安全擦除）、`0x29`（两阶段 `GetData` + `dataType`/`propertyId` 拆分 + `IOMemoryDescriptor`）、`0x19`（`GetEnvVar`，`var=69` 26 B `ACMPoolInfo`）与 `0x2c`（`SetEnvVar`）。

## 状态

- **主机**：纯 C 独立单元测试（`tests/minimal_acm_host_test.c`）在 `-Wall -Wextra -Werror` 下全通过；全部内核编译单元可在无板级头文件依赖下干净通过 XNU `arm64e-apple-ios27.0.0` 交叉编译。
- **真机**（小米平板 7 `uke`，SM7675，macOS 27.3 `26C5035r`，`acm=3`，2026-12-10）：`LAContext` 跨进程凭据往返 100% 无损还原且 `coreauthd` 零崩溃；系统设置「允许任何来源」连续故意输错 2 次密码（30 次 `cmd=0x04` 全部返回 `ok` → `err=-7`，`setCredential:0` 干净擦除旧密码槽）后第 3 次输入正确密码一次通过（`spctl --status` → `assessments disabled`）。

## 维护

维护者拥有仓库和发布决定。UniXNU 文档记录驱动及其状态，不接管维护。
