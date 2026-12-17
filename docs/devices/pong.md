# Nothing Phone \(2\) \(pong\)

[Chengdong-Yu/UniXNU-pong](https://github.com/Chengdong-Yu/UniXNU-pong)

<div v-pre>

Nothing Phone \(2\), native iPhone17,2 iOS18.6.2/22G100 Darwin24 arm64e/PAC

Source record: [porting.toml](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/porting.toml), `08c1f94ba60ea57db4ddb4bfe20cff983d09931e`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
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
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [native-root-source](#native-root-source) | `host-verified` |

## Configuration {#configuration}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#configuration-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#configuration-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#configuration-procedure}

- Native22G100board/profile/arm64e source selection
- Build native source and qualify hardware results separately

### Development findings {#configuration-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#configuration-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#configuration-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#configuration-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#configuration-evidence}

- `source`: [Native22G100board/profile/arm64e source selection; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Firmware and boot {#firmware}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#firmware-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#firmware-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#firmware-procedure}

- PongUEFI and original signed Qualcomm firmware integration
- Build native source and qualify hardware results separately

### Development findings {#firmware-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#firmware-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#firmware-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#firmware-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#firmware-evidence}

- `source`: [PongUEFI and original signed Qualcomm firmware integration; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## CPU and interrupts {#cpu}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#cpu-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#cpu-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#cpu-procedure}

- EightCPU PSCI/GIC and native timer
- Build native source and qualify hardware results separately

### Development findings {#cpu-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#cpu-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#cpu-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#cpu-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#cpu-evidence}

- `source`: [EightCPU PSCI/GIC and native timer; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Memory and DMA {#memory}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#memory-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#memory-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#memory-procedure}

- Native4KiB ownership and physical DMA translation
- Build native source and qualify hardware results separately

### Development findings {#memory-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#memory-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#memory-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#memory-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#memory-evidence}

- `source`: [Native4KiB ownership and physical DMA translation; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Storage and root {#storage}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#storage-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#storage-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#storage-procedure}

- NativeUFS/APFS and128GB writableData
- Build native source and qualify hardware results separately

### Development findings {#storage-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#storage-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#storage-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#storage-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#storage-evidence}

- `source`: [NativeUFS/APFS and128GB writableData; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Display {#display}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#display-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#display-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#display-procedure}

- Native brightness and hardware display output
- Build native source and qualify hardware results separately

### Development findings {#display-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#display-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#display-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#display-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#display-evidence}

- `source`: [Native brightness and hardware display output; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Input {#input}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#input-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#input-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#input-procedure}

- GoodixIRQ and nativeHID/button integration
- Build native source and qualify hardware results separately

### Development findings {#input-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#input-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#input-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#input-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#input-evidence}

- `source`: [GoodixIRQ and nativeHID/button integration; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## GPU {#gpu}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#gpu-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#gpu-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#gpu-procedure}

- A730/Turnip/Metal hardware rendering and per-processVA
- Build native source and qualify hardware results separately

### Development findings {#gpu-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#gpu-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#gpu-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#gpu-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#gpu-evidence}

- `source`: [A730/Turnip/Metal hardware rendering and per-processVA; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Network {#network}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#network-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#network-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#network-procedure}

- PongQCA6490 nativeWiFi; actual cellular qualification separate
- Build native source and qualify hardware results separately

### Development findings {#network-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#network-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#network-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#network-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#network-evidence}

- `source`: [PongQCA6490 nativeWiFi; actual cellular qualification separate; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Audio {#audio}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#audio-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#audio-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#audio-procedure}

- AudioReach/TFA9873 nativeIOAudio2 and software decoding
- Build native source and qualify hardware results separately

### Development findings {#audio-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#audio-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#audio-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#audio-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#audio-evidence}

- `source`: [AudioReach/TFA9873 nativeIOAudio2 and software decoding; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Power {#power}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#power-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#power-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#power-procedure}

- Native battery/externalpower and AW20036Glyph
- Build native source and qualify hardware results separately

### Development findings {#power-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#power-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#power-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#power-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#power-evidence}

- `source`: [Native battery/externalpower and AW20036Glyph; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Image assembly {#packaging}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#packaging-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#packaging-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#packaging-procedure}

- Native kernel/bindings/closure/boot pipeline
- Build native source and qualify hardware results separately

### Development findings {#packaging-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#packaging-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#packaging-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#packaging-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#packaging-evidence}

- `source`: [Native kernel/bindings/closure/boot pipeline; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## Diagnostics {#diagnostics}

`implemented`

Components: `PongPlatform24`.

### Hardware and dependencies {#diagnostics-inputs}

- PongSM8475 actualDT/firmware and native22G100 originalABI

### Configuration {#diagnostics-configuration}

- board.toml selectsios-18.6.2-22G100 andarm64e

### Procedure {#diagnostics-procedure}

- RealSIM/IPA/WAN/QMI status with no fabricated networking state
- Build native source and qualify hardware results separately

### Development findings {#diagnostics-findings}

- Native source compiles; real SIM identities, network registration, IPv4/IPv6 WAN and cellular-only HTTP200 are observed; native calls/SMS and call audio remain incomplete

### Completion criteria {#diagnostics-completion}

- Matching native kernel/runtime boots
- Actual interface functions observed and remaining limits recorded

### Current limits {#diagnostics-limits}

- Native ABI/firmware inputs remain local
- Native calls/SMS, microphone PCM, receiver call audio, slow-frame and preview scenarios remain under qualification

### Next action {#diagnostics-next_action}

- Repair native call policy and qualify actual calls/SMS and audio routes

### Evidence {#diagnostics-evidence}

- `source`: [RealSIM/IPA/WAN/QMI status with no fabricated networking state; seeREADME for actual device evidence and limits](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/kits/PongPlatform24/NATIVE_IOS18E.md)

## native-root-source {#native-root-source}

`host-verified`

Components: `PongPlatform24`.

### Hardware and dependencies {#native-root-source-inputs}

- Native22G100 original ABI and Pong private firmware remain local

### Configuration {#native-root-source-configuration}

- Root source checkout with pinned driver gitlinks; no copied native-source overlay

### Procedure {#native-root-source-procedure}

- Compile native bootstrap/UI and complete source kernel from root
- Read requested REC files using native read-only APFS
- Temporary boot matching runtime without automatic restart

### Development findings {#native-root-source-findings}

- services302 new bootstrap/input compiled and ran original launchd; real input reports observed
- Native read-only APFS obtained actual UID/GID and requested baseband files without a full-system capture

### Completion criteria {#native-root-source-completion}

- Root scripts consume root sources and driver submodules
- Existing component licenses remain in their repositories; removed legacy sources are no longer linked

### Current limits {#native-root-source-limits}

- Native VoLTE support remains false although physical IMS registration is real; calls/SMS are not qualified
- The source IOHIDDevice private ABI from upstream iOS17 is not reused on22G100 arm64e

### Next action {#native-root-source-next_action}

- Repair the native call policy and actual voice/SMS path

### Evidence {#native-root-source-evidence}

- `host`: [Full native22G100 arm64e kernel link returned0 from root sources and pinned driver submodules; native bootstrap/UI compilation returned0](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/migration/ios18e/services302-native-bootstrap-input-filesystem.md)
  Command: <code>scripts/build-pong-ios18e.py --phase full --configuration DEVELOPMENT --chained --optimize-size with local ABI/firmware inputs</code>. Revision: `ddc0a02d6d940f0e79ee4a598970cf2980b676f3`.
- `device`: [Original launchd, actual input and physical IMS registration observed; native calls/SMS still incomplete](https://github.com/Chengdong-Yu/UniXNU-pong/blob/08c1f94ba60ea57db4ddb4bfe20cff983d09931e/migration/ios18e/services302-native-bootstrap-input-filesystem.md)
  Command: <code>fastboot boot services300/boot-final/pong-xnu-initial.img with services302 runtime; two bounded USB captures</code>. Revision: `ddc0a02d6d940f0e79ee4a598970cf2980b676f3`.

</div>
