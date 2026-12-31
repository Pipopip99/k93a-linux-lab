# Draft for Orchard or Project Cascadia

Local draft only. Check whether [Cascadia #43](https://github.com/rzxvx/Project-Cascadia/issues/43) already has a follow-up before considering publication.

## K93a storage identification after bootloader initialization

Could someone with existing, authorized observations from **iPad2,4 / K93aAP / S5L8942X** clarify the storage interface on their unit?

The [Orchard bring-up report](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/docs/bring-up/k93a.md#L197-L212) describes the static 12H321 tree before bootloader initialization. The [board DTS](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8942x-k93a.dts#L210-L219) deliberately omits flash. Separately, [Cascadia #43](https://github.com/rzxvx/Project-Cascadia/issues/43#issuecomment-7268809060) reports the 030800P profile and a VFL failure. The [Cascadia profile selector](https://github.com/rzxvx/Project-Cascadia/blob/b2f8658411c838b1bffae8cd6cda1a2609add269/devices/a5/patches/files/drivers/mtd/nand/apple/sftl_mount.c#L35-L81) infers that label from geometry. I have no hardware result to contribute and the target unit's NAND is unknown.

If the information is already available, these non-identifying details would help distinguish the hypotheses.

- Was the tree static or captured after initialization? Was `ppn-device` absent, zero, one, or another value?
- Which storage translation class was observed on the active path? Was this on iOS 8.4.1, 9.3.5 or another release?
- Is there an existing independent confirmation of bus count, CAUs per bus, page size and MLC/SLC pages per block on a 16 GB K93a?
- Has [PR #138](https://github.com/rzxvx/Project-Cascadia/pull/138) been evaluated on K93a? If so, which revision and which milestone was reached — VFL, SFTL, LwVM or repeatable read-only logical block access?

Please share only a short redacted summary. No device identifiers, raw trees, logs, keys or dumps are needed. This request calls for no new probing or device changes.

Suggested documentation note for discussion

> On K93a the static Apple tree suggests raw MLC. Another iPad2,4 report identified a possible PPN geometry but failed to load VFL. Keep internal storage disabled until the interface and translation format have been independently verified on this board.

No change to installation status, DT bindings or write support is proposed.
