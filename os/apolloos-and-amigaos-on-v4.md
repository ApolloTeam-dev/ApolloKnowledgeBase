---
title: Running on Apollo V4 under ApolloOS and AmigaOS
type: reference
owner: WDrijver
status: reviewed
origin: ai-assisted
components: [general]
applies_to:
  core: "any"
  os: [apolloos-r10, amigaos-3.9, amigaos-3.2]
sources:
  - "Not yet collected"
---

## Summary

Guidelines for programs that run on Apollo V4 hardware under ApolloOS R10,
AmigaOS 3.9 or AmigaOS 3.2. Read this for every Apollo V4 project.

**This file is only partly covered.** It points to the files that exist so
far. For anything else, tell the user that the knowledge base does not cover
OS-specific guidelines yet.

## Details

### Detecting Apollo V4 hardware

Gate 68080 code on AttnFlags bit 10 and FPU code on the 68881 flag at run
time.
In scripts, `ApolloControl DETECT` returns 0 on a 68080; flashing a Core or
ROM, soft-kicking a ROM and the V4 settings are done with ApolloFlash,
ApolloMap and ApolloControl under every OS:
[commands/apollo-v4-cli-tools.md](commands/apollo-v4-cli-tools.md).

### OS functions per target OS

No content yet.

### Using SAGA features through the OS

- Maggie 3D: always through [libraries/maggie-library.md](libraries/maggie-library.md),
  never through the Maggie registers (they can change in any future core),
  and read [pitfalls/maggie-library-side-effects.md](pitfalls/maggie-library-side-effects.md)
  first.

### Known traps on V4 under AmigaOS

See `os/pitfalls/`.

## Differences from AmigaOS / AROS / 68060

No content yet.

## Do / Don't

- DO check the project's target OS list (its AGENTS.md) before using an OS
  function, and use only functions available in every target OS.
- DO test a program that fails under ApolloOS under AmigaOS 3.x on a V4 as
  well. If it works there, the working hypothesis is that ApolloOS (or its
  ROM) is incompatible: fix ApolloOS, with AmigaOS's behaviour as the
  specification (AGENTS.md section 2).
- DON'T work around ApolloOS behavior that differs from AmigaOS, not even
  with program settings, another program version or a slower CPU setup.
  Report it as an issue in github.com/ApolloTeam-dev/ApolloOS.R10 instead.
