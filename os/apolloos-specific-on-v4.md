---
title: ApolloOS-specific on Apollo V4
type: reference
owner: WDrijver
status: reviewed
origin: ai-assisted
components: [general]
applies_to:
  core: "any"
  os: [apolloos-r10]
related:
  - os/apolloos-and-amigaos-on-v4.md
  - os/commands/apollo-v4-cli-tools.md
  - os/pitfalls/aros-exec-differs-for-amigaos-modules.md
sources:
  - "ApolloOS-Port R8 (D20), commits daf5bad, c29d71a, 0747763, 15a0ea4; V4 test 2026-11-24"
  - "ApolloOS-R10-Dev db40c46b (PR 280), rom/kernel/kernel_romtags.c and rom/boot/start.c; V4 test with EXP 48.28-beta, 2027-01-01"
  - "EXP 48.28-beta, 48.29-beta and 48.30-beta from ApolloSoftware, RomTags read on a PC, 2027-01-01"
---

## Summary

What is specific to ApolloOS R10: features that only ApolloOS offers, and
where ApolloOS differs from AROS (m68k), the code base it was forked from.
Only relevant for projects that target ApolloOS alone, and for work on
ApolloOS itself (github.com/ApolloTeam-dev/ApolloOS.R10). Programs that also
target AmigaOS 3.9 or 3.2 should follow `os/apolloos-and-amigaos-on-v4.md`
instead.

**This file has no content yet.** If your task depends on it, tell the user
that the knowledge base does not cover ApolloOS-specific topics yet.

## Details

### Architecture

No content yet.

### Libraries

No content yet.

### Devices

ApolloOS R10 has no storage drivers of its own. It uses the ones it shares
with AmigaOS, from the Expansion ROM (EXP) at `$F00000`-`$F3FFFF`: the
256 KB area that C:ApolloExpROM flashes and ApolloUpdate always flashes
together with the ROM.

- At boot the ROM scans the EXP for RomTags, but takes only six of them,
  by name: `scsi.device` (IDE/CF), `sagasd.device` (SD card),
  `ptable.library`, `fat95`, `exfat-handler` and `apollo.resource`. The other
  modules in the EXP (68040/680x0.library, processor.resource, ODFileSystem,
  ApolloSupport, VampireFastMem) are skipped; ApolloOS has its own
  processor.resource.
- `apollo.resource` is the new name of `vampire.resource`, from EXP
  48.30-beta. EXP 48.29-beta and older hold it as `vampire.resource`, and the
  ROM takes that name too. An EXP has only one of the two names, so a program
  that must run with both opens `apollo.resource` first and then
  `vampire.resource`. ApolloOS has no copy of its own: without it in the EXP,
  `OpenResource()` returns NULL.
- ApolloOS R10 up to 9.9.21-beta scans only the first 192 KB and knows only
  the old name. It finds no resource in EXP 48.30-beta, where
  `apollo.resource` sits at `$F3183C`.
- There is no fallback: the AROS ata.device, sagasd.device, gayle_ata and
  storage hidds were removed. A V4 without a current EXP has no disk
  drivers under ApolloOS R10.
- The IDE driver keeps the name `scsi.device`; open that name, not
  `ata.device`.
- dosboot does not scan partitions. Drives are mounted from their RDB (or,
  for FAT/exFAT cards, by the EXP drivers) as on AmigaOS.

### Filesystems

FAT volumes are served by `fat95` from the EXP, exFAT by `exfat-handler`
from the EXP. The AROS fat-handler is not part of R10. A mountlist for a
FAT partition names no `FileSystem`: DosType `0x46415400` ("FAT\0") finds
fat95 through FileSystem.resource.

### Commands

ApolloFlash (flash a Core or a ROM), ApolloMap (soft-kick a ROM) and
ApolloControl (read and set V4 settings) are in `C:`; R10's Startup-Sequence
runs `ApolloControl ID=2`. See
[commands/apollo-v4-cli-tools.md](commands/apollo-v4-cli-tools.md).

### Datatypes

No content yet.

### Build structure

No content yet.

## Differences from AmigaOS / AROS / 68060

- AROS m68k stopped scanning `$F00000`-`$F80000` for RomTags in 2024;
  ApolloOS R10 scans `$F00000`-`$F3FFFF` again, with the name whitelist
  above (see Devices).
- AmigaOS ROM modules run in an AROS exec. Where AROS exec behaved
  differently, R10 follows AmigaOS: see
  `os/pitfalls/aros-exec-differs-for-amigaos-modules.md`.

## Do / Don't

- DON'T assume AROS behavior applies to ApolloOS without checking this file
  or the ApolloOS.R10 source.
