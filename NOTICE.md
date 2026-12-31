# Attribution and license scope

Copyright (c) 2026 K93a Linux Lab contributors.

The [MIT license](LICENSE) covers the original Python tools, tests, documentation,
configuration choices and report presentation contributed to this project.
External projects retain their own terms. No rights in third-party code,
documents, trademarks, artwork, Apple firmware or private device data are
granted by this project. There are no bundled third-party implementations.
References were checked on 31 December 2026 UTC.

## Orchard installer rule

[OrchardLinux/tools, rules.rs lines 279–288](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/crates/flow/src/rules.rs#L279-L288)
at `483d8562fbc8d4ed88f15bc8f47257e708bd3952` defines the decision about using
a device's entire storage. The [installer calls this check](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/crates/flow/src/rules.rs#L517-L520).
The [earlier revision with the reviewed condition](https://github.com/OrchardLinux/tools/blob/f2071024270a4bf5a722f9fb74cb2dbc8cea0a16/crates/flow/src/rules.rs#L180-L182)
was introduced by [change #334](https://github.com/OrchardLinux/tools/commit/f2071024270a4bf5a722f9fb74cb2dbc8cea0a16).
The [installation guide](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/docs/install.md#L162-L171) confirms the ARM32 exclusion.

The [orchard-flow crate manifest](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/crates/flow/Cargo.toml#L1-L6) inherits the
[workspace license](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/Cargo.toml#L20-L24), **GPL-2.0-or-later**.
See the [upstream LICENSE](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/LICENSE) and [upstream NOTICE](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/NOTICE).
The pear artwork and the Orchard Linux name have separate terms. No such
artwork is included, and no endorsement is claimed.

The local [auditor](k93a/audit.py) records the conclusion of a source review.
It checks the revision and the SHA-256 digest of the complete user-supplied
source file, in addition to its [Git blob ID](evidence/lock.json). It stores
no Rust expression or function body and does not execute upstream code.
A changed input requires a fresh assessment. The digest establishes identity
with the reviewed bytes only.

## External USB-NBD project

[olekkut/ipad2-k93a-orchard-linux](https://github.com/olekkut/ipad2-k93a-orchard-linux/blob/2263712cfc6bf2e2e1c05ed80b4e4e7fb5e44aad/README.md) is an **external reference only**.
At [revision 2263712c](https://github.com/olekkut/ipad2-k93a-orchard-linux/tree/2263712cfc6bf2e2e1c05ed80b4e4e7fb5e44aad)
no explicit reuse license was identified in the tree, README, or reviewed
server and launcher files. No permission to copy or distribute that material
is assumed. No server, scripts, screenshots, binaries, sample images or
source excerpts from that project are included, fetched or launched here.

[The file layout reference](https://github.com/olekkut/ipad2-k93a-orchard-linux/blob/2263712cfc6bf2e2e1c05ed80b4e4e7fb5e44aad/nbd/k93a-nbd-server.c#L111-L137) identifies the `K93ACOW1`
format. [cow.py](k93a/cow.py) is this project's Python check of local file
structure and base-image identity. Its [test inputs](tests/test_storage.py)
are generated in memory. The external implementation is not a dependency.

## Other technical sources

| Public source | Use here and upstream terms |
|---|---|
| [Orchard device catalog](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/devices/k93a/device.toml) and [Apple tree reader](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/src/orchard/apple/adt_tree.py) | Board identity, status, and binary-format context. Default **GPL-2.0-or-later** under the [LICENSE](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/LICENSE) and [NOTICE](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/NOTICE). The local filter reports a restricted set of indicators. |
| [Orchard Linux kernel](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/COPYING) | GPL version 2 only with Linux syscall exception at the kernel level. File terms vary. The [K93a DTS](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8942x-k93a.dts#L1-L3), [shared DTSI](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8942x.dtsi#L1-L3) and [RTC include](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/apple-d1946-rtc.dtsi#L1-L3) identify **GPL-2.0 OR MIT**. No kernel sources, DTBs, modules or upstream configuration files are included. [Our fragment](configs/k93a-usb-nbd.config) selects public Kconfig options for this experiment. |
| [Project Cascadia](https://github.com/rzxvx/Project-Cascadia/blob/b2f8658411c838b1bffae8cd6cda1a2609add269/LICENSE), [VFL lookup](https://github.com/rzxvx/Project-Cascadia/blob/b2f8658411c838b1bffae8cd6cda1a2609add269/devices/a5/patches/files/drivers/mtd/nand/apple/sftl_mount.c#L197-L310) and [proposal #138](https://github.com/rzxvx/Project-Cascadia/pull/138) | The [original file](https://github.com/rzxvx/Project-Cascadia/blob/b2f8658411c838b1bffae8cd6cda1a2609add269/devices/a5/patches/files/drivers/mtd/nand/apple/sftl_mount.c#L1-L5) and the [proposed revision](https://github.com/Angel996/Project-Cascadia/blob/777464bd1fdc343072c892b2d2526fe8fb335eab/devices/a5/patches/files/drivers/mtd/nand/apple/sftl_mount.c#L1-L5) identify **GPL-2.0-only**. [The proposed pointer interpretation](https://github.com/Angel996/Project-Cascadia/blob/777464bd1fdc343072c892b2d2526fe8fb335eab/devices/a5/patches/files/drivers/mtd/nand/apple/sftl_mount.c#L270-L291) informs our [limited Python model](k93a/vfl.py). It uses synthetic traces, with no upstream C code, patches, test files or NAND data. |
| [Motur-cmd/cascadia-k93](https://github.com/Motur-cmd/cascadia-k93/blob/4db53020ed2cab4f211de004908f98d80111decc/README.md#L1-L23) | Comparison with a different board, iPad2,1. Default **AGPL-3.0-or-later** with [per-path exceptions](https://github.com/Motur-cmd/cascadia-k93/blob/4db53020ed2cab4f211de004908f98d80111decc/LICENSING.md), including **GPL-2.0-only** for the NAND and driver directories. |
| [libimobiledevice diagnostics tool](https://github.com/libimobiledevice/libimobiledevice/blob/d575e482df84eab43d84cbd8670e63892992bd20/tools/idevicediagnostics.c#L1-L18) | The cited source file declares **LGPL-2.1-or-later**. Only its documented capability is referenced. No library, executable or device access is used. |
| [Devicetree Specification, section 5](https://devicetree-specification.readthedocs.io/en/stable/flattened-format.html) | Binary format reference. The [v0.3 specification notice](https://github.com/devicetree-org/devicetree-specification/blob/ba2aa679679fc4fedf67130f18a6f0ecc4cf0382/source/license.rst) states [Apache-2.0](https://github.com/devicetree-org/devicetree-specification/blob/ba2aa679679fc4fedf67130f18a6f0ecc4cf0382/LICENSE). No specification text or diagrams are reproduced. |
| [Python](https://docs.python.org/3/license.html) | The tools use an existing Python 3 installation and its standard library. The interpreter and libraries are distributed separately under the PSF license and applicable component notices. |

Linked issue comments and hardware reports are evidence from their authors.
Links do not imply a license to republish their contents. The external sources
used for local verification are excluded from this distribution. The
[research report](docs/REPORT.ru.md) distinguishes local observations,
reported hardware results and hypotheses.
