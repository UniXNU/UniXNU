# AirNir

Start with the [adaptation procedure](/porting/gpu) for board inputs, source changes, build integration and verification order.

Offline AIR to NIR to IR3 compiler kit. Qualifies the shader path without a GPU submission.

| Repository | Maintainer | Scope |
| --- | --- | --- |
| [AirNir](https://github.com/UniXNU/AirNir) | [UniXNU](https://github.com/UniXNU) | Offline AIR to NIR to IR3 compiler kit. Qualifies the shader path without a GPU submission. |

## State

Direct Apple AIR -> Mesa NIR -> Adreno 740 IR3 compilation is now the mainline shader path inside [NativeMetal](/drivers/native-metal) (`cpp/air-to-nir`), replacing the deprecated `metal2vulkan` / Turnip runtime. `AirNir` remains available as the standalone offline compiler kit for qualifying shader lowering without GPU submission.

## Build

Use the kit README for its offline compiler build and supported inputs. For device graphics integration, follow [GPU and NativeMetal adaptation](/porting/gpu) and [NativeMetal](/drivers/native-metal).
