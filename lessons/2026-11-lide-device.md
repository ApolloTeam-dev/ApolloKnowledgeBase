---
title: lide.device (V4 scsi.device) 48.14 moved to the AKB build defaults
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [source-code]
components: [toolchain, devs]
applies_to:
  core: "any"
  os: [amigaos-3.2, apolloos-r10]
  mode: [os-friendly]
tags: [makefile, ndk, vasm, hunk, section, linking, move16, resident, macos]
related:
  - toolchain/target-os-headers.md
  - toolchain/vasm-assembler.md
  - toolchain/c-compiler-options.md
  - toolchain/compiler-variants.md
  - toolchain/project-makefile.md
sources:
  - "lide.device V4 backend 48.14 (ApolloSoftware Drivers/scsi.device), Makefile change of 2026-11-24"
  - "ApolloCrossDev GCC-6.50-Dev, macOS install built 2026-11-16; GCC-6.50-Dev-MacOS.sh and GCC-6.50-Dev-Linux.sh at commit 053c5ad10 (2026-11-24)"
---

## Project

lide.device with the Apollo V4 Fast-IDE backend, installed as `scsi.device`
48.14 (the previous published release in ApolloSoftware is 48.13). The device
had its own Makefile: GCC-6.50-Stable, `-Os -mcpu=68060`, gas for two small
assembler files. On 2026-11-24 the Makefile was moved to the AKB defaults:
GCC-6.50-Dev, `-noixemul -O2 -m68080 -m68881 -ffast-math -fomit-frame-pointer`,
libnix and NDK 3.2 include paths, vasm. Built on macOS; the developer
tested the new build on a V4 and reported it OK on 2026-11-24.

## What went well

- All four variants (cache, no cache, no read-ahead, experimental postinc)
  built with GCC-6.50-Dev without errors or warnings on the first attempt.

## What went wrong

- The old Makefile pointed at `Compilers/GCC-6.50-Stable`, which was not
  installed; the build failed until the compiler path was changed.
- The NDK 3.2 path from the KB and the Makefile template,
  `<prefix>/m68k-amigaos/ndk32-include/Include_H`, does not exist in this
  install. Neither install script (`GCC-6.50-Dev-MacOS.sh`,
  `-Linux.sh`) creates `ndk32-include` or `ndk39-include`; they run amiga-gcc
  `make all NDK=3.2`, which installs into `ndk-include`.
- `apollo-build`'s `find-acd.sh` does not check that the NDK folders exist.

## What the AI got wrong

- It first planned to build with the project's own Makefile flags
  (`-mcpu=68060`, GCC-6.50-Stable) because they were "tested on hardware",
  and only switched when the developer asked for the AKB defaults.
- On macOS it created `bootblock.s` and then ran `rm bootblock.S`. The
  default macOS filesystem is case-insensitive, so both names are the same
  file and the new source was deleted. Renaming `.S` to `.s` on macOS needs
  `git mv` or a two-step rename, or writing the new file after removing the
  old one.
- It told the developer that the pending GCC-6.50-Dev reinstall would add
  `ndk32-include`. The install scripts show it would not.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| The install scripts do not create `ndk32-include` or `ndk39-include` | (SRC) `GCC-6.50-Dev-MacOS.sh`, `GCC-6.50-Dev-Linux.sh` at 053c5ad10 | none | `grep ndk`; NDK only through `make all NDK=3.2` |
| The 48.14 build with the AKB defaults (GCC-6.50-Dev, `-O2 -m68080`, vasm) works on a V4 | Developer report, 2026-11-24 | not recorded | Hardware test of the built device |

## Candidates for distillation

- `toolchain/target-os-headers.md` and `toolchain/c-compiler-options.md`:
  correct the NDK paths to what the install scripts create (`ndk-include` for
  NDK 3.2), or record which ApolloCrossDev version creates
  `ndk32-include/Include_H` and `ndk39-include`.
- ApolloCrossDev `Projects/_makefiles/Makefile`: same path fix, or a check
  that fails when `C_INCL_NDK` does not exist.
- `skills/apollo-build/scripts/find-acd.sh`: report a `PROBLEM=` when the NDK
  folder the template uses is missing.
- `toolchain/pitfalls/gcc-misc-traps.md` or a host note: on macOS, `foo.S`
  and `foo.s` are the same file.
