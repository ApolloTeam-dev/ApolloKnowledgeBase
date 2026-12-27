---
title: Start with simple 1-cycle instructions, then measure
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, optimization, method, baseline, instruction-choice]
related:
  - core/best-practices/fewer-and-shorter-instructions.md
  - core/best-practices/close-loops-with-dbra.md
  - core/cpu-68080/execution-units.md
  - core/cpu-68080/performance-counters.md
sources:
  - "Gunnar (core developer), best practice for 68080 code, 2026-12-02 (relayed by WDrijver)"
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
---

## Goal

Speed with little risk: short code of 1-cycle instructions is fast and easy to
check.

## Technique

1. **Use what the coding guidelines name for the job** (G): MOVE16 for copies, CLR8
   and CLR16 for clears, ADDIW.L, CMPIW.L, MOVIW.L, MOVS, MOVZ, MOVE2, and 128-bit
   AMMX for bulk data. Check in the [decoder map](../cpu-68080/decoder/index.md)
   that the instruction is implemented.
2. **Otherwise write the simple version first** (G, 2026-12-02): the shortest code of
   1-cycle instructions such as MOVE, ADD, SUB, AND, OR, EOR, shifts, LEA, ADDQ,
   MOVEQ and DBF.
3. **Measure it** with real data sizes
   ([performance-counters.md](../cpu-68080/performance-counters.md)).
4. **Only then try a complex instruction.** Keep it when it is clearly faster for
   the sizes that occur.

```asm
sum:    bra.s   .start
.loop:  add.l   (a0)+,d2        ; one instruction per element
.start: dbra.l  d0,.loop
        rts
```

## Evidence

| Claim | Source |
|---|---|
| Simple 1-cycle instructions first, then measure | (G, 2026-12-02) |
| The instructions named for copies, clears and constants | (G) coding guidelines, guidelines for AI 2, 4, 6 and 7 |

## When not to use

Code that runs once: write the simple version and measure nothing.
