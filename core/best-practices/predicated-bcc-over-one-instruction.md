---
title: Use bcc.s over one instruction as a conditional instruction
type: best-practice
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, branches, predication, conditional]
related:
  - core/cpu-68080/branches-and-prediction.md
  - core/cpu-68080/prm/optimizing.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rule 5) and 2.6"
---

## Goal

Speed: a faster way to execute a single instruction that follows a `bcc.s`
(official).

## Technique

Branch with `bcc.s` over exactly one instruction. The 68080 executes the pair
as a conditional instruction (official, see
[prm/optimizing.md](../cpu-68080/prm/optimizing.md)).

```asm
    cmp.l   d1,d0
    bge.s   .skip
    move.l  d1,d0           ; executed only when d0 < d1
.skip:
```

## Evidence

No evidence beyond the PRM's statement above.

## When not to use

- When the skipped code is more than one instruction: then it is an ordinary
  branch.
