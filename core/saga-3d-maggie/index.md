---
title: SAGA 3D (Maggie) overview
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, other]
components: [saga-3d-maggie]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [saga, maggie, 3d, maggie-library, texture]
related:
  - os/libraries/maggie-library.md
  - core/saga-registers/maggie-3d.md
  - core/pitfalls/maggie-span-usage.md
  - core/best-practices/prefer-library-calls-for-saga-chips.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md), SAGA part"
  - "WDrijver (maintainer), Maggie only through maggie.library, 2026-12-21"
---

## Summary

Maggie is the SAGA 3D chip. **Programs use it only through
[maggie.library](../../os/libraries/maggie-library.md)**, in every execution mode,
`os-takeover` included (G, coding guidelines; WDrijver, 2026-12-21).

## Details

### What Maggie does (G, coding guidelines)

- Texture mapping with compressed truecolour textures.
- 16-bit and 32-bit screens.
- Bilinear filtering, a depth buffer check and alpha blending.

Use Maggie for texture mapping when you can. For simple 8-bit texture mapping, as
in a rotozoomer, the CPU has the TEX instruction
([tex.md](../cpu-68080/prm/ammx/tex.md)).

### Where to look

| Topic | File |
|---|---|
| How to use it | [maggie-library.md](../../os/libraries/maggie-library.md) |
| Reading a buffer that Maggie has drawn | [maggie-span-usage.md](../pitfalls/maggie-span-usage.md) |
| Registers, for work on maggie.library itself | [maggie-3d.md](../saga-registers/maggie-3d.md) |

For anything else, tell the user that the knowledge base does not cover it yet.

## Differences from AmigaOS / AROS / 68060

- Classic Amiga chipsets have no 3D or texture mapping unit.

## Do / Don't

- DO use maggie.library for all 3D.
- DON'T write, suggest or sketch code that programs the Maggie registers: they can
  change in any future core.
- DON'T invent register addresses or bit meanings.
