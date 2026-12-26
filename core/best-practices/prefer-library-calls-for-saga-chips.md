---
title: Library calls for the SAGA chips (maggie.library required for Maggie)
type: best-practice
owner: WDrijver
status: reviewed
origin: ai-assisted
basis: [other]
components: [saga-audio-arne, saga-video-isabelle, saga-3d-maggie]
applies_to:
  core: "any"
  os: [any]
tags: [saga, arne, isabelle, maggie, library, apollolib, maggie-library, registers]
related:
  - core/saga-registers/index.md
  - os/libraries/maggie-library.md
  - toolchain/apollolib/index.md
  - core/saga-audio-arne/index.md
  - core/saga-video-isabelle/index.md
  - core/saga-3d-maggie/index.md
sources:
  - "WDrijver (maintainer), library calls for the SAGA chips, 2026-11-04"
  - "WDrijver (maintainer), Maggie only through maggie.library, 2026-12-21"
  - "maggie.library, github.com/RMortenB/MaggieLibrary (the author's source, golden source)"
  - "ApolloLib, github.com/WDrijver/ApolloCrossDev Projects/ApolloLib"
---

## Goal

Code that keeps working when the SAGA hardware or its use changes. A library
call hides register layouts, core differences and setup order, so the
program doesn't depend on them.

## Technique

| Chip | Use | Strength | Source |
|---|---|---|---|
| Maggie (SAGA 3D) | maggie.library | **Required** (WDrijver, 2026-12-21) | github.com/RMortenB/MaggieLibrary (the author's source, golden source) |
| Arne (SAGA audio) | ApolloLib | Preferred (WDrijver, 2026-11-04) | github.com/WDrijver/ApolloCrossDev, `Projects/ApolloLib` |
| Isabelle (SAGA video) | ApolloLib | Preferred (WDrijver, 2026-11-04) | github.com/WDrijver/ApolloCrossDev, `Projects/ApolloLib` |

### Maggie: maggie.library only

Every program that draws 3D on the V4 uses maggie.library, in every
execution mode, `os-takeover` (games, demos) included (WDrijver,
2026-12-21):

- maggie.library covers everything a program needs from Maggie: transform,
  lighting, clipping, triangles, polygons, sprites, textures and the depth
  buffer.
- It is fast and efficient: the CPU-side setup is tuned for the 68080, and
  the span unit gets one span per scanline.
- **The Maggie registers can change in any future core.** maggie.library
  follows those changes; a program that writes `$DFF250`–`$DFF28F` itself
  breaks, and once released it stays broken for its users.

So never write code that programs the Maggie registers, not even in a
snippet, a benchmark or a "faster" variant, and don't suggest it. When
maggie.library seems to lack something, say so and point to the author's
repository; don't fill the gap with register writes. The register pages
([core/saga-registers/maggie-3d.md](../saga-registers/maggie-3d.md),
[core/saga-3d-maggie/registers.md](../saga-3d-maggie/registers.md)) exist
for work on maggie.library itself.

### Arne and Isabelle: ApolloLib preferred

- An official library for Arne and Isabelle is in development. Until it is
  released, ApolloLib is the best choice for library calls to Arne and
  Isabelle. It is described in
  [toolchain/apollolib/](../../toolchain/apollolib/index.md); check its
  [fixed bugs and remaining limits](../../toolchain/pitfalls/apollolib-known-bugs.md)
  first.
- maggie.library is described in
  [os/libraries/maggie-library.md](../../os/libraries/maggie-library.md).
  When you need more than that file covers, the author's repository is the
  golden source.
- The registers are documented in
  [core/saga-registers/](../saga-registers/index.md), for library work and
  for code that must access them directly.

## Evidence

| Variant | Measurement | Core | Test setup |
|---|---|---|---|
| maggie.library instead of the Maggie registers | Required: the registers can change in any future core | any | Statement (WDrijver, 2026-12-21) |
| ApolloLib instead of the Arne and Isabelle registers | Preferred: a best practice, not a forced rule | any | Statement (WDrijver, 2026-11-04) |

## When not to use

- **Maggie: never.** The only code that programs the Maggie registers is
  maggie.library itself.
- **Arne and Isabelle:** this is a best practice, not a rule. Direct
  register access stays allowed, for example in `os-takeover` code (games,
  demos) or where ApolloLib has no call for what you need. When you write to
  SAGA registers directly, say so, as AGENTS.md section 2 asks.
