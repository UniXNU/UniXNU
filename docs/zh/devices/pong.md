# Nothing Phone \(2\)（pong）

[Chengdong-Yu/UniXNU-pong](https://github.com/Chengdong-Yu/UniXNU-pong)

<div v-pre>

Nothing Phone \(2\), native iPhone17,2 iOS18.6.2/22G100 Darwin24 arm64e/PAC

源记录: [porting.toml](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/porting.toml), `08c1f94ba60ea57db4ddb4bfe20cff983d09931e`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `implemented` |
| [显示](#display) | `implemented` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [网络](#network) | `implemented` |
| [音频](#audio) | `implemented` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |
| [native-root-source](#native-root-source) | `host-verified` |

## 配置 {#configuration}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#configuration-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#configuration-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#configuration-procedure}

- Native22G100board/profile/arm64e source selection
- Build native source and qualify hardware results separately

### 开发经验 {#configuration-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#configuration-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#configuration-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#configuration-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#configuration-evidence}

- `source`: [Native22G100board/profile/arm64e source selection; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 固件与启动 {#firmware}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#firmware-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#firmware-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#firmware-procedure}

- PongUEFI and original signed Qualcomm firmware integration
- Build native source and qualify hardware results separately

### 开发经验 {#firmware-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#firmware-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#firmware-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#firmware-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#firmware-evidence}

- `source`: [PongUEFI and original signed Qualcomm firmware integration; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## CPU 与中断 {#cpu}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#cpu-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#cpu-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#cpu-procedure}

- EightCPU PSCI/GIC and native timer
- Build native source and qualify hardware results separately

### 开发经验 {#cpu-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#cpu-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#cpu-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#cpu-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#cpu-evidence}

- `source`: [EightCPU PSCI/GIC and native timer; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 内存与 DMA {#memory}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#memory-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#memory-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#memory-procedure}

- Native4KiB ownership and physical DMA translation
- Build native source and qualify hardware results separately

### 开发经验 {#memory-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#memory-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#memory-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#memory-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#memory-evidence}

- `source`: [Native4KiB ownership and physical DMA translation; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 存储与根卷 {#storage}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#storage-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#storage-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#storage-procedure}

- NativeUFS/APFS and128GB writableData
- Build native source and qualify hardware results separately

### 开发经验 {#storage-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#storage-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#storage-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#storage-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#storage-evidence}

- `source`: [NativeUFS/APFS and128GB writableData; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 显示 {#display}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#display-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#display-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#display-procedure}

- Native brightness and hardware display output
- Build native source and qualify hardware results separately

### 开发经验 {#display-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#display-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#display-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#display-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#display-evidence}

- `source`: [Native brightness and hardware display output; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 输入 {#input}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#input-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#input-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#input-procedure}

- GoodixIRQ and nativeHID/button integration
- Build native source and qualify hardware results separately

### 开发经验 {#input-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#input-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#input-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#input-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#input-evidence}

- `source`: [GoodixIRQ and nativeHID/button integration; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## GPU {#gpu}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#gpu-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#gpu-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#gpu-procedure}

- A730/Turnip/Metal hardware rendering and per-processVA
- Build native source and qualify hardware results separately

### 开发经验 {#gpu-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#gpu-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#gpu-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#gpu-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#gpu-evidence}

- `source`: [A730/Turnip/Metal hardware rendering and per-processVA; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 网络 {#network}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#network-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#network-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#network-procedure}

- PongQCA6490 nativeWiFi; actual cellular qualification separate
- Build native source and qualify hardware results separately

### 开发经验 {#network-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#network-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#network-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#network-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#network-evidence}

- `source`: [PongQCA6490 nativeWiFi; actual cellular qualification separate; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 音频 {#audio}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#audio-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#audio-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#audio-procedure}

- AudioReach/TFA9873 nativeIOAudio2 and software decoding
- Build native source and qualify hardware results separately

### 开发经验 {#audio-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#audio-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#audio-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#audio-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#audio-evidence}

- `source`: [AudioReach/TFA9873 nativeIOAudio2 and software decoding; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 电源 {#power}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#power-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#power-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#power-procedure}

- Native battery/externalpower and AW20036Glyph
- Build native source and qualify hardware results separately

### 开发经验 {#power-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#power-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#power-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#power-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#power-evidence}

- `source`: [Native battery/externalpower and AW20036Glyph; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 镜像组装 {#packaging}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#packaging-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#packaging-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#packaging-procedure}

- Native kernel/bindings/closure/boot pipeline
- Build native source and qualify hardware results separately

### 开发经验 {#packaging-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#packaging-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#packaging-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#packaging-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#packaging-evidence}

- `source`: [Native kernel/bindings/closure/boot pipeline; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## 诊断 {#diagnostics}

`implemented`

组件: `PongPlatform24`.

### 硬件与依赖 {#diagnostics-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### 配置 {#diagnostics-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### 操作步骤 {#diagnostics-procedure}

- RealSIM/IPA/WAN/QMI status with no fabricated networking state
- Build native source and qualify hardware results separately

### 开发经验 {#diagnostics-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### 完成条件 {#diagnostics-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### 当前范围 {#diagnostics-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### 下一步 {#diagnostics-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### 证据 {#diagnostics-evidence}

- `source`: [RealSIM/IPA/WAN/QMI status with no fabricated networking state; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## native-root-source {#native-root-source}

`host-verified`

组件: `PongPlatform24`.

### 硬件与依赖 {#native-root-source-inputs}

- Native22G100 original ABI and Pong private firmware remain local

### 配置 {#native-root-source-configuration}

- Root source checkout with pinned driver gitlinks; no copied native-source overlay

### 操作步骤 {#native-root-source-procedure}

- Compile native bootstrap/UI and complete source kernel from root
- Read requested REC files using native read-only APFS
- Temporary boot matching runtime without automatic restart

### 开发经验 {#native-root-source-findings}

- services302 new bootstrap/input compiled and ran original launchd; real input reports observed
- Native read-only APFS obtained actual UID/GID and requested baseband files without a full-system capture

### 完成条件 {#native-root-source-completion}

- Root scripts consume root sources and driver submodules
- Existing component licenses remain in their repositories; removed legacy sources are no longer linked

### 当前范围 {#native-root-source-limits}

- Native VoLTE support remains false although physical IMS registration is real; calls/SMS are not qualified
- The source IOHIDDevice private ABI from upstream iOS17 is not reused on22G100 arm64e

### 下一步 {#native-root-source-next_action}

- Repair the native call policy and actual voice/SMS path

### 证据 {#native-root-source-evidence}

- `host`: [Full native22G100 arm64e kernel link returned0 from root sources and pinned driver submodules; native bootstrap/UI compilation returned0](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/migration/ios18e/services302-native-bootstrap-input-filesystem.md)
  Command: <code>scripts/build-pong-ios18e.py --phase full --configuration DEVELOPMENT --chained --optimize-size with local ABI/firmware inputs</code>. Revision: `ddc0a02d6d940f0e79ee4a598970cf2980b676f3`.
- `device`: [Original launchd, actual input and physical IMS registration observed; native calls/SMS still incomplete](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/migration/ios18e/services302-native-bootstrap-input-filesystem.md)
  Command: <code>fastboot boot services300/boot-final/pong-xnu-initial.img with services302 runtime; two bounded USB captures</code>. Revision: `ddc0a02d6d940f0e79ee4a598970cf2980b676f3`.

</div>
