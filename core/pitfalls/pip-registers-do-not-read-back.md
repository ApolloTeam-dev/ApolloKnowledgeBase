---
title: The PIP registers do not read back in the $DFExxx shadow area
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured]
measured_on: "Core 12895"
components: [saga-video-isabelle]
applies_to:
  core: "Core 12895"
  os: [any]
tags: [saga, pip, read-back, shadow, registers]
related:
  - core/saga-registers/pip.md
  - core/saga-registers/chunky-plane.md
  - core/saga-registers/index.md
sources:
  - "ApolloOS-Port test/tools/PipProbe.c (WDrijver, 2026-12-08), run on a V4 with Core 12895"
  - "ApolloOS-Port docs/plan-r18-opaque.md, section 'B result' (the SAGA PIP window drag of ApolloOS R10)"
---

## Symptom

A program reads a PIP register at its shadow address to learn the PIP's
state, for example the DMA row length of PIP 2 at `$DFE3C2` to see whether
another program has that PIP on, or to save the PIP setup before changing
it. The read returns `$0000` whatever was written, so the PIP looks off
and unused. A program that trusts it takes over a PIP that is in use, or
restores a setup of zeros.

## Cause

The write-only registers from `$DFF000` to `$DFF1FF` read back at the same
offset in `$DFE000`-`$DFE1FF` (for example GFXMODE at `$DFE1F4`, see
[chunky-plane.md](../saga-registers/chunky-plane.md)). That range ends below
the PIP registers (`$DFF3B0`-`$DFF3E2`, [pip.md](../saga-registers/pip.md)).
Their addresses in the `$DFExxx` area do not return what was written: PIP 2's
X start written with `$0123` and with `$0456` read `$0000` both times, as did
all of PIP 2's shadow words. (M)

## Wrong

```c
/* "Is PIP 2 free?" - always yes: the shadow reads 0 */
if (*(volatile UWORD *)0xDFE3C2 == 0)
    use_pip2();
```

## Right

Keep your own copy of every value written to a PIP register, and agree on
which program owns which PIP instead of probing for it. ApolloOS R10, for
example, leaves PIP 1 to applications and uses PIP 2 for its own window
drag, without testing PIP 2 first.

```c
static UWORD pip2_rowlen;               /* the program's own copy */

static void pip2_set_rowlen(UWORD bytes)
{
    pip2_rowlen = bytes;
    *(volatile UWORD *)0xDFF3C2 = bytes;   /* PIP 2 DMA row length: 0 = off */
}
```

## Detection

Write a test value to a PIP register while the PIP is off (its DMA row
length 0, so nothing is shown) and read the address `$1000` lower; restore
the register afterwards. ApolloOS-Port's `test/tools/PipProbe.c` does this
for PIP 2's X start.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| PIP 2's shadow words `$DFE3B0`-`$DFE3C2` read `$0000`; X start written `$0123`, then `$0456`, read `$0000` both times | (M) | Core 12895 | PipProbe, one run on a V4, PIP 2 off |
| GFXMODE does read back at `$DFE1F4` (`$0A05` on the Workbench, `$0503` with a 640x480 15-bit screen shown) | (M) | Core 12895 | Rgb15Check and direct reads during the same session |
