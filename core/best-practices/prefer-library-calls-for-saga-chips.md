---
title: Library calls for the SAGA chips (maggie.library required for Maggie)
type: best-practice
owner: WDrijver
status: reviewed
origin: ai-assisted
basis: [core-developer, other]
components: [saga-audio-arne, saga-video-isabelle, saga-3d-maggie]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [saga, arne, isabelle, maggie, library, apollolib, maggie-library, registers]
related:
  - core/saga-registers/index.md
  - os/libraries/maggie-library.md
  - toolchain/apollolib/index.md
  - core/saga-audio-arne/index.md
  - core/saga-video-isabelle/index.md
  - core/saga-3d-maggie/index.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "WDrijver (maintainer), library calls for the SAGA chips, 2026-11-04"
  - "WDrijver (maintainer), Maggie only through maggie.library, 2026-12-21"
  - "maggie.library, github.com/RMortenB/MaggieLibrary (the author's source, golden source)"
  - "ApolloLib, github.com/WDrijver/ApolloCrossDev Projects/ApolloLib"
---

## Goal

Code that keeps working when the SAGA hardware or its use changes. A library
call hides register layouts and setup order, so the
program doesn't depend on them.

## Technique

| Chip | Use | Strength | Source |
|---|---|---|---|
| Maggie (SAGA 3D) | maggie.library | **Required** (G, coding guidelines; WDrijver, 2026-12-21) | github.com/RMortenB/MaggieLibrary (the author's source, golden source) |
| PIP (picture in picture, part of Isabelle) | ApolloLib | **Required** (G, coding guidelines: "Never code pip directly - Always use Library") | github.com/WDrijver/ApolloCrossDev, `Projects/ApolloLib`. It loads and switches a PIP; position and format are not covered yet: ask the user |
| Arne (SAGA audio) | ApolloLib | Preferred (WDrijver, 2026-11-04) | github.com/WDrijver/ApolloCrossDev, `Projects/ApolloLib` |
| Isabelle (SAGA video), all but PIP | ApolloLib | Preferred (WDrijver, 2026-11-04) | github.com/WDrijver/ApolloCrossDev, `Projects/ApolloLib` |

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
repository; don't fill the gap with register writes. The register page
([core/saga-registers/maggie-3d.md](../saga-registers/maggie-3d.md)) exists
for work on maggie.library itself.

### Arne and Isabelle: ApolloLib preferred

- Two things the core developer asks for in any case (G, coding guidelines): play
  every sound with SAGA DMA, without mixing by the CPU, AHI or SDL mixer; and use
  the hardware pointer sprite instead of drawing a pointer with the CPU.
- For a game screen, writing the mode (`$DFF1F4`) and the picture address
  (`$DFF1EC`) directly is fine (G).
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

| Claim | Source |
|---|---|
| Never program Maggie or PIP directly | (G) coding guidelines, SAGA part |
| The Maggie registers can change in any future core | WDrijver, 2026-12-21 |
| ApolloLib for Arne and Isabelle: a best practice, not a forced rule | WDrijver, 2026-11-04 |

## When not to use

- **Maggie and PIP: never.** Only maggie.library, ApolloLib and the OS program
  those registers.
- **Arne and Isabelle:** this is a best practice, not a rule. Direct
  register access stays allowed, for example in `os-takeover` code (games,
  demos) or where ApolloLib has no call for what you need. When you write to
  SAGA registers directly, say so, as AGENTS.md section 2 asks.
