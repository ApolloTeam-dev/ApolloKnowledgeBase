---
title: "Simple 1-cycle instructions first, complex 68080 instructions only after a measured baseline"
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, optimization, method, baseline, ammx, instruction-choice]
related:
  - core/best-practices/fewer-and-shorter-instructions.md
  - core/best-practices/use-fusable-pairs.md
  - core/best-practices/close-loops-with-dbra.md
  - core/cpu-68080/superscalar-issue.md
  - core/cpu-68080/new-instructions-core-12883.md
sources:
  - "Gunnar (core developer), best practice for 68080 code, 2026-12-02 (relayed by WDrijver)"
---

## Goal

Speed with the least risk: short code built from the 68080's 1-cycle
instructions is fast, pairs in the second pipe and is easy to verify. A
complex instruction (AMMX, the new 68080 moves, multiply-accumulate) only
pays when a measurement shows it does.

## Technique

1. **Write the simple version first** (G): the shortest code that uses
   1-cycle instructions (MOVE, ADD/SUB, AND/OR/EOR, shifts, LEA, ADDQ/SUBQ,
   MOVEQ, DBF), in fusable pairs where possible.
2. **Measure it**: cycles with `movec ccc` (see
   [performance-counters.md](../cpu-68080/performance-counters.md)), on the
   target core, with the real data sizes.
3. **Only then try the complex instruction**, and keep it only when it
   beats the measured baseline by a clear margin, on the target core, for
   the sizes that occur. Offer it as an option with its measurement, not as
   the default.

```asm
; first: simple 1-cycle instructions, fused move pairs
copy:   move.l  (a0)+,(a1)+         ; two of these issue as one 8-byte move
        move.l  (a0)+,(a1)+
        dbf     d0,copy             ; DBF can issue in the second pipe
```

## Evidence

The technique is the core developer's (G, 2026-12-02). The measurements
that backed it were made on Core 12870 and were removed; measure again on
the latest development core to add evidence.

## When not to use

- When a measurement already shows the complex instruction wins for the
  data at hand, use it, but keep the simple version for cores and sizes
  where it does not.
- For code that runs once, measure nothing: write the simple version.
