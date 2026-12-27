# Project Notice: Official Scope, Architecture, and Third-Party Monorepos

Multiple single-device native macOS / iOS porting repositories for Snapdragon hardware and related promotional coverage have recently appeared online. This notice states the official scope, architectural principles, and boundaries of UniXNU.

## Official Scope and No-Sponsorship Policy

- Official UniXNU repositories are published only under [github.com/UniXNU](https://github.com/UniXNU), with documentation at [unixnu.com](https://unixnu.com) and recorded ports listed under [Supported devices](/devices/).
- **UniXNU does not accept any form of sponsorship, donation, or commercial funding.**
- Any third-party repositories, prebuilt installer images, social-media promotions, or personal donation/payment channels outside the official organization are neither maintained by nor affiliated with UniXNU.

## Project Scope and Upstream Origins

UniXNU is a cross-device open-source framework, component ecosystem, and build system for running Darwin / XNU on non-Apple ARM64 hardware—spanning UEFI boot loading, Apple Device Tree generation, kernel collection linking, XNU patches, and shared graphics, display, and peripheral drivers—not merely a boot menu.

Many public single-device ports directly reuse or adapt core components from UniXNU and upstream open-source projects (such as Droid-VM and Mesa). While reuse under permissive open-source licenses is lawful when license terms are met, downplaying upstream foundations or presenting such ports as independent from-scratch implementations does not reflect the underlying work.

## On Single-Device Monorepos

UniXNU follows a layered model—shared upstream core, common SoC layers, and separate board repositories (see [Device repository](/porting/device-repository))—so that kernel, GPU, display, and common driver improvements benefit all supported devices without duplicated effort.

Many recent third-party projects detach from the upstream layout (without preserving a fork relationship), copying, renaming, and collapsing multiple upstream repositories into a standalone single-device **monorepo**. UniXNU does not endorse this approach:

- Detaching code into isolated single-device repositories prevents common fixes from flowing across devices and forces duplicated work across the community.
- As target OS versions evolve, standalone monorepos fragment maintenance rather than strengthening shared upstream infrastructure.

## Promotional Framing and Non-Equivalent Comparisons

Running macOS or iOS natively on non-Apple hardware remains an experimental low-level engineering effort with hardware limitations, full data erasure requirements, and software licensing boundaries.

UniXNU does not endorse consumer-oriented promotional copy in technical repository READMEs, nor performance comparisons made under asymmetric setups or against unmerged experimental branches presented as representative of upstream components. Do not purchase hardware specifically to run these experimental ports.
