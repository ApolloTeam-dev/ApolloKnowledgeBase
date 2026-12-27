---
title: Order instructions so that neighbours are independent
type: best-practice
owner: TuKo1982
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, superscalar, scheduling, dependencies, groups]
related:
  - core/cpu-68080/execution-units.md
  - core/cpu-68080/prm/instruction-fusing.md
  - core/best-practices/use-all-32-registers.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
---

## Goal

Speed: instructions run in the same cycle only when they don't depend on each
other.

## Technique

Give neighbouring instructions different destinations. The core developer's
example (G):

```asm
; good: three instructions with three destinations at every step
    add.l   d0,d1
    add.l   d0,d2
    add.l   d0,d3
    and.w   #$ff,d1
    and.w   #$ff,d2
    and.w   #$ff,d3

; not good: every instruction waits for the one before it
    add.l   d0,d1
    and.w   #$ff,d1
    not.l   d1
    add.l   d0,d2
    and.w   #$ff,d2
    not.l   d2
```

The exception is a fusing pair: put its two instructions next to each other (G,
[instruction-fusing.md](../cpu-68080/prm/instruction-fusing.md)).

When one calculation is a long chain, work on two or three independent parts at a
time and interleave them. The 32 data registers give room for that
([use-all-32-registers.md](use-all-32-registers.md)).

## Evidence

| Claim | Source |
|---|---|
| Independent groups are good, a chain on one destination is not | (G) coding guidelines, rule 3 |
| A group must be independent, or a valid fusing pair | (G) coding guidelines, introduction |

## When not to use

When the second chain needs so many registers that values go to memory.
