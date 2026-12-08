---
title: One 32-bit read of VPOSR and VHPOSR can return a torn beam position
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
tags: [beam, vposr, vhposr, vbeampos, custom-chips, read]
related:
  - core/saga-registers/index.md
sources:
  - "ApolloOS-Port test/tools/BeamCheck.c (WDrijver, 2026-12-08), run on a V4 with Core 12895"
  - "Pull request ApolloTeam-dev/ApolloOS #160 (VBeamPos as one 32-bit read; not taken for ApolloOS R10), reviewed in ApolloOS-Port docs/apolloos-pr-review-2026-12.md"
  - "AROS graphics.library VBeamPos (arch/m68k-amiga/graphics/vbeampos.c): the double read"
---

## Symptom

Code that reads the vertical beam position with one 32-bit read of VPOSR
and VHPOSR (`$DFF004`, both words at once) and takes bits 18-8 as the line
sometimes gets a line number that steps back or jumps ahead: about once per
frame in a tight loop. Timing loops and raster waits built on it misfire.

## Cause

The two words are not latched together for a long read: the high bits of
the line (VPOSR) and its low byte (VHPOSR) can come from different lines
when the line changes between them. (M) A single read of one word is fine;
the combination is what tears.

## Wrong

```asm
        move.l  $dff004,d0          ; VPOSR and VHPOSR in one read
        lsr.l   #8,d0
        and.l   #$7ff,d0            ; line (bits 10-0): sometimes torn
```

## Right

Read VHPOSR, then VPOSR, then VHPOSR again, and repeat while the two
VHPOSR line bytes differ, as graphics.library's VBeamPos() does:

```c
volatile struct Custom *custom = (struct Custom *)0xdff000;
UWORD v1, v2;

for (;;)
{
    v1 = custom->vhposr >> 8;          /* line bits 7-0 */
    v2 = custom->vposr;                /* line bits 10-8 in bits 2-0 */
    if (v1 == (custom->vhposr >> 8))
        break;                         /* no line change in between */
}
line = v1 | ((v2 & 7) << 8);
```

Or call `VBeamPos()`.

## Detection

Read the line in a tight loop under `Disable()` and count steps back that
are not the wrap at the end of a frame, and jumps of more than one line;
with thousands of reads per frame, neither should happen.
ApolloOS-Port's `test/tools/BeamCheck.c` does this for both methods.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| 32-bit read: 73 steps back and 71 jumps of more than one line in 198 frames; double read: 0 and 0 in 199 frames | (M) | Core 12895 | BeamCheck, 2,000,000 reads per method under Disable() (about 10,000 per frame), on the ApolloOS R10 Workbench (1280x720); the same counts in three earlier runs on the same core |
