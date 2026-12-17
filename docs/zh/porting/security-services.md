# 安全与 Apple 服务适配

请先完成 [平台与内存](/zh/porting/platform) 和 [UFS 存储](/zh/porting/ufs)。本页涵盖内核加解密与钥匙串服务、受验根卷，以及 Apple ID、iCloud、APNs 与 Apple Music 所需的运行时兼容层。

## 1. 内核加密 (`SoftwareAES`) {#software-aes}

[SoftwareAES](/zh/drivers/software-aes) 基于 XNU 注册的 corecrypto 例程实现 `IOAESAccelerator`:

- **加密模式**: `getSupportedOptions()` 返回 `5`，支持 AES-CBC (0/1)、AES-ECB (2/3) 与 AES-CTR (4/5)，允许 `IOAESIV *` 为空 (全零 IV)。
- **每设备密钥派生**: 基于 `/chosen/unique-chip-id` (可选弱链接回退到 `native_aks_device_id()`) 派生 `0x8a4`、`0x899` 与 `0x89c` 密钥。
- **本地硬件选择器模拟**: 可通过 `/chosen/fairplay-local-selectors` 或弱回调 `native_aes_local_hardware_selectors()` 启用 UID 派生选择器模拟。
- **macOS 必需**: `AppleImage4` 在启动阶段等待 `IOAESAccelerator` 服务发布。

## 2. 钥匙串与锁屏状态 (`AppleKeyStoreState`) {#apple-key-store-state}

[AppleKeyStoreState](/zh/drivers/apple-key-store-state) 通过 `aks=1` 启用，提供软件密钥封装、锁屏状态管理与 selector 43 引用密钥支持:

- **持久化身份文件**: 通过 `NativeKeyStoreIdentityFile.h` 从 Data 卷读取 `/private/var/.unixnu-aks-identity-v1` (严格校验 `VNODE_LOOKUP_NOFOLLOW_ANY`、root 所有、`0600` 权限与单硬链)，保证重启后钥匙串、Wi-Fi 与蓝牙配对密钥持久有效。
- **macOS 软锁屏与登录**: macOS 构建不传 `aks-sls=3`; selector `17`/`35` 对用户会话句柄 (`< -3`) 返回 `kIOReturnNotFound` (`0xe00002f0`)，让 `LocalAuthentication` 走 PAM/OpenDirectory 校验密码; selector `8`/`32` (`aks_lock_device`) 锁存软锁屏标志，使空密码 selector `9` 返回 `kIOReturnNotPermitted` (`0xe00002e2`)，唤醒后 `loginwindow` 正确显示锁屏输入界面。
- **Selector 43 DER 引用密钥**: `NativeKeyStoreRefKey.h` 实现规范 ASN.1 DER TLV/dict 编解码与全部 8 个对称操作 (`oc`/`oe`/`ow`/`od`/`ouw`/`ocwe`/`ocww`/`odel`)，使用 `'UXRK'` / `'UXRC'` 封装格式，iOS/iPadOS 默认开启，macOS 默认关闭，可用 `aks-refkey` 调整。

## 3. 受验根存储 (`VerifiedRoot`) {#verified-root}

[VerifiedRoot](/zh/drivers/verified-root) 按块校验只读系统卷 (`OS`、`SystemOS` 及 macOS 的 `App`)，通过 `scripts/make-root-policies.py` 生成签名策略包 `kernel.macho.vroot` 并由 DarwinBoot 传入 `/chosen/memory-map/RootPolicies`。详见 [完整性与启动策略](/zh/concepts/security)。

## 4. Apple ID、iCloud 与 APNs {#apple-id-icloud}

| 组件 | 作用 |
| --- | --- |
| `unique-chip-id` + 持久化 AKS 身份 | 提供跨重启稳定的设备标识与钥匙串封装 |
| `MobileGestalt` / ADT 产品属性 | 提供一致的机型、序列号与能力声明 (见 [平台身份](/zh/guide/mobilegestalt)) |
| `IdsCompat` | 兼容 `identityservicesd` 设备注册、推送令牌与 APNs 连接状态 |
| `AppleAuthCompat` | 兼容 `akd` (AuthKit) 与 Apple ID 登录流程 |

## 5. Apple Music 与媒体 DRM {#apple-music-drm}

- **`CoreFPHelper` + `MusicBridge`**: 桥接 FairPlay 会话与 `SoftwareAES` (`0x899`/`0x89c`) 及 `AppleKeyStoreState` 持久身份，支持 Apple Music 播放与授权握手。
- **Widevine 回退**: 在无法提供硬件 FairPlay 证明的流媒体场景中，配合 [视频编解码](/zh/porting/video) 提供 Widevine 回退路径。

## 验证清单

1. 在组件目录运行 `python3 test_software_aes.py` 与 `python3 test_closed_boundary.py` 全部通过。
2. Wi-Fi 与蓝牙配对密钥在重启后保持有效。
3. macOS 休眠唤醒后正确弹出锁屏并接受用户密码解锁。
4. Apple ID 登录与 APNs 推送通道正常工作。

## 下一步

继续 [电源、温控与休眠](/zh/porting/power)，或返回 [驱动适配清单](/zh/porting/drivers)。
