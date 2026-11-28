---
title: Write fusable instruction pairs back to back
type: best-practice
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, fusing, 3-operand, quad-move]
related:
  - core/cpu-68080/prm/instruction-fusing.md
  - core/cpu-68080/superscalar-issue.md
  - core/pitfalls/fused-copy-overlap.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 2.4"
---

## Goal

Speed: two instructions that fuse behave as one. A copy plus an operation
becomes one 3-operand instruction; two long moves become one quad move.

## Technique

Write the pair adjacent, in the order of the PRM's fusing table
([prm/instruction-fusing.md](../cpu-68080/prm/instruction-fusing.md)).
Write the copy and then the operation naturally, without trying to avoid the
copy.

```asm
    move.l  d0,d2           ; copy ...
    add.l   d1,d2           ; ... and operate: fuses to add.l d1,d0,d2

    move.l  (a0)+,(a1)+     ; two long moves ...
    move.l  (a0)+,(a1)+     ; ... fuse to one quad move

    moveq   #0,d3
    move.b  (a2),d3         ; fuses to a zero-extending byte load
```

## Evidence

The PRM's fusing table (official): a fused pair is treated by the core as a
single instruction.

## When not to use

- Fused `move.l (an)+,(am)+` pairs read 8 bytes before writing: never use
  them for a forward copy whose destination is less than 8 bytes ahead of the
  source. See [fused-copy-overlap.md](../pitfalls/fused-copy-overlap.md).
- `subq.l #1,dn` + `bpl` does not fuse; `fsub` does not fuse.
