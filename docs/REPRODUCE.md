# Offline reproduction

The commands below use Python 3.9+ and its standard library. Run from the repository root. None of the checks downloads software or contacts an iPad. Only use local, regular files from a trusted source. Keep private inputs outside this repository. The example paths are placeholders.

## Repeat the self-contained checks

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m k93a.vfl
python3 -B -m k93a --help
```

On 2026-12-31 UTC all 38 tests passed with Python 3.9.6. The source checks for all three sets were rerun on the reviewed public files and reproduced the committed JSON reports byte for byte. The two synthetic binary tree parsers were also exercised against every truncated prefix of their sample inputs and 5,000 deterministic mutation trials. This is a limited regression check. No hardware or kernel build was tested.

The suite covers the reviewed include graph, a P105 positive control, pinned evidence consistency, wrong-board inputs, truncation, class filtering, kernel option checks, COW index validation and the synthetic VFL experiment. See [recorded results](../evidence/vfl-synthetic.json). No firmware, real Apple tree, compiled K93a DTB or root disk is distributed. The tests use constructed inputs and are independent of external repositories.

## Repeat the source checks with existing snapshots

[lock.json](../evidence/lock.json) names repositories, commits, relative paths and expected Git blob IDs. Each source root must contain the following three directories. Only the nine named files are required. Preserve bytes, line endings and final newlines. A file's URL uses `https://github.com/OWNER/REPO/blob/COMMIT/PATH`. No unreviewed fetch or repository code execution is part of the checker.

```text
snapshot/
  orchard/
    devices/k93a/device.toml
    docs/devices/k93a.md
  linux/
    arch/arm/boot/dts/apple/   (Makefile, K93a, P105, shared SoC, RTC)
    arch/arm/configs/orchard_applearmv7_defconfig
  tools/
    crates/flow/src/rules.rs
```

| Selection | orchard | linux | tools |
|---|---|---|---|
| `main` | `f9caa509` | `bc59d8bd` | `483d8562` |
| `pin` | `f9caa509` | `16d52905` from [upstream.lock](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/kernel/upstream.lock) | `483d8562` |
| `release` | `25dac831` | `1e8484f0` from [v0.4.6](https://github.com/OrchardLinux/orchard/releases/tag/v0.4.6) | `483d8562` |

The [installer assessment](../NOTICE.md#orchard-installer-rule) checks the full SHA-256 of the reviewed Rust file and its source revision independently of the lock. The result records a manual interpretation and includes the source line range. The tools comparison deliberately stays fixed. No claim is made about the historical installer paired with that release. Git blob IDs identify file content. They do not authenticate a release or prove that a full working tree belongs to the specified commit.

```sh
python3 -B -m k93a audit ../inputs/main --selection main
python3 -B -m k93a audit ../inputs/pinned --selection pin
python3 -B -m k93a audit ../inputs/release --selection release
```

Compare with [main](../evidence/main.json), [pin](../evidence/pin.json) and [release](../evidence/release.json). An unknown file revision stops the check. Audit the change manually before changing the lock or any expected result. The source scanner checks specific assignments and includes in the pinned files. It does not implement TOML, Rust, Kconfig or the device tree compiler.

## Screen candidate files

```sh
python3 -B -m k93a config ../inputs/resolved/.config
python3 -B -m k93a dtb ../inputs/s5l8942x-k93a.dtb
python3 -B -m k93a adt ../inputs/board.adt --origin static
python3 -B -m k93a ioreg ../inputs/registry.plist
python3 -B -m k93a cow ../inputs/base.img ../inputs/session.cow --base-sha256 "$EXPECTED_BASE_SHA256"
```

- **config** screens the final generated `.config` for built-in RAM, NBD and USB dependencies and disabled storage support. The [proposed fragment](../configs/k93a-usb-nbd.config) is intentionally incomplete on its own. In particular the ARM architecture must come from the resolved build. A shared Orchard defconfig is expected to trigger review. See [Orchard H2FMI](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/drivers/mtd/devices/Kconfig#L220-L247), [Cascadia PPN](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/drivers/mtd/nand/apple/Kconfig) and the separate [A5X driver](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/drivers/misc/Kconfig#L640-L653).
- **dtb** accepts a single [flattened device tree v17](https://devicetree-specification.readthedocs.io/en/stable/flattened-format.html) with the [reviewed root compatible list](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8942x-k93a.dts#L27-L31). It flags known flash node names and compatible strings even on disabled nodes. It cannot detect every alternative name, an address-only mapping or a later bootloader modification. It is a conservative screen, not a substitute for full parsing and final-tree review.
- **adt** reads an unwrapped Apple tree with the reviewed three-entry identity. It reports only coarse states of three fields at one path. For format context see [Orchard ADT handling](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/src/orchard/apple/adt_tree.py). `--origin` is mandatory. `runtime` is solely a label the caller supplies. Use it only with independently established provenance. A zero or missing flag never classifies raw NAND. `synthetic` is for fixtures. Wrapped images, other board names and unsupported encodings are rejected.
- **ioreg** accepts XML or binary plist from previously saved data. It matches a small list of class names in selected fields, excludes free-form text and reports no unit identifier. [IORegistry support](https://github.com/libimobiledevice/libimobiledevice/blob/d575e482df84eab43d84cbd8670e63892992bd20/tools/idevicediagnostics.c#L74-L75) does not guarantee usable results on a particular OS. Treat an empty result as unknown. Neither class names nor a plist prove board identity.
- **cow** reads the [K93ACOW1 format](https://github.com/olekkut/ipad2-k93a-orchard-linux/blob/2263712cfc6bf2e2e1c05ed80b4e4e7fb5e44aad/nbd/k93a-nbd-server.c#L111-L137). Stop any writer first. Supply a SHA-256 digest recorded independently when the overlay was created. The check verifies the base digest, size, header, slot bounds and uniqueness. It rejects orphaned slots as well. Even a matching digest cannot establish overlay provenance. File data, ext4 integrity and crash consistency remain unchecked. The checker does not serve, merge or change either file. The [external USB-NBD project](../NOTICE.md#external-usb-nbd-project) is linked for reference only and is not part of this distribution.

A zero exit status means a report was produced. **It never means safe to install.** Code 2 indicates invalid input, changed source or a usage error. Code 3 requests review of a DTB or kernel configuration. The CLI intentionally suppresses private file contents in diagnostic output. Validate arguments locally and avoid sharing terminal history, full logs, exception traces, or private inputs. Use only trusted plists and trees. The size limit on small inputs is 16 MiB and does not make arbitrary files safe to parse.
