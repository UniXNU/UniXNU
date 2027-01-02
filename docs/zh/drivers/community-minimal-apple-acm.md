# MinimalAppleACM（社区）

面向无 Apple SEP 安全隔区硬件的 UniXNU ARM64 平台的极简软件版 `AppleCredentialManager` IOKit 驱动。用于恢复依赖 `LocalAuthentication` 的图形化高权限授权弹窗（系统设置「允许任何来源」、「密码」App 解锁、Gatekeeper 放行等），并可与 [MinimalAppleSEP](/zh/drivers/community-minimal-apple-sep) 配套完成端到端加密凭据校验。

| 仓库 | 维护者 | 范围 |
| --- | --- | --- |
| [MinimalAppleACM](https://github.com/TongHuaQWQ/MinimalAppleACM) | [TongHuaQWQ](https://github.com/TongHuaQWQ) | 无硬件依赖的软件 `AppleCredentialManager` / `AppleCredentialManagerUserClient` 驱动，通过启动参数 `acm=0\|1\|2\|3` 门控（默认关闭，采用延迟 `OSMetaClass` 注册，零 IORegistry 占用）。 |

## 设计与边界

- **非硬件 SEP**：上下文句柄、每上下文 `8 × 256 B` 数据槽及传输种子仅保存在内核内存中，不声称硬件数据保护、SecureToken 或生物识别。
- **`dataType=7` v2 加密传输解包**：纯整数实现 `HKDF-SHA256(salt=handle[16], ikm=seed_dt13[32], info="acm_transport")` + `AES-256-GCM`（16 B IV、空 AAD、16 B 认证标签），在内核态解包 `LocalAuthenticationCore` 加密凭据。
- **与 [MinimalAppleSEP](/zh/drivers/community-minimal-apple-sep) 的伴生联动**：导出零编译期耦合的内核桥接接口（`minimal_acm_is_ready_kernel`、`minimal_acm_copy_passphrase_kernel`、`minimal_acm_attach_verified_passphrase_kernel`）。同时开启 `acm=3 sep=3` 时，`MinimalAppleSEP` 通过该桥接解包 `AppleKeyStore sel=42` 传入的 16 B ACM 句柄，并在真实验密通过后回写已验证标志；两驱动亦可各自独立运行。
- **Fail-Closed 与 300 秒单调 TTL 复用**：未验证上下文以及生物识别独占（`TouchID`/`FaceID`/`DeviceOwnerAuthenticationWithBiometrics`）、`Watch`/`Companion` 策略均严格返回 `satisfied=0`；仅在 `MinimalAppleSEP` 验证通过后，`cmd=0x03` 对允许密码的策略返回 `satisfied=1, state=2`，受 **300 秒单调 TTL** 约束，超时或收到 `cmd=0x09`、`cmd=0x28 (dt=1|7)`、`cmd=0x02` 时立即清零并擦除槽位。
- **已实现命令（`acm=3`）**：`0x16`、`0x24`/`0x34`/`0x01`、`0x25`/`0x12`、`0x02`、`0x13`、`0x03`、`0x04`、`0x09`、`0x28`、`0x29`、`0x19`（含 `var=69` 26 B `ACMPoolInfo`）与 `0x2c`。

## 状态

- **主机**：纯 C 独立单元测试（`tests/minimal_acm_host_test.c`，含 macOS 27.3 真实 `dt=7` AES-256-GCM 向量、1-bit 标签篡改拒收、策略过滤与 300 s TTL 过期测试）在 `-Wall -Wextra -Werror` 下全通过。
- **真机**（小米平板 7 `uke`，SM7675，macOS 27.3 `26C5035r`，`acm=3 sep=3`，2026-12-13）：`LAContext` 跨进程凭据往返、系统设置 Gatekeeper 授权（`spctl --status` → `assessments disabled`）、「密码」App `dt=7` 加密解锁及 300 s TTL 均真机实证通过，`coreauthd` 零崩溃。

## 维护

维护者拥有仓库和发布决定。UniXNU 文档记录驱动及其状态，不接管维护。
