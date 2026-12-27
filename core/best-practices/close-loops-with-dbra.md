---
title: Close loops with dbra, and dbra.l for 32-bit counters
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
tags: [68080, loops, dbra, branches]
related:
  - core/cpu-68080/branches-and-prediction.md
  - core/best-practices/code-size-and-placement.md
  - core/cpu-68080/prm/integer/dbcc-l.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "Gunnar (core developer), answers to Willem's questions on the coding guidelines, 2026-12-11 (relayed by WDrijver)"
---

## Goal

Speed: "Loops can sometimes/often be free, or very low cost" (G).

## Technique

"DBRA is always the recommended loop instruction" (G, 2026-12-11). Use `dbra` for a
16-bit counter and `dbra.l` for a 32-bit counter. The core developer's general
loop:

```asm
    bra.s   .start
.loop:
    clr.l   (a0)+           ; the loop body
.start:
    dbra.l  d0,.loop
```

- The `bra.s` to the `dbra` makes the counter the number of turns, and 0 turns
  work.
- The counter is a data register, D0-D31. Pointers are address registers. Then the
  EA unit steps the pointer and the ALU counts, independently of each other (G).
- When the body needs an index, keep it in an address register and step it with
  `addq`, `adda` or `lea`:

```asm
    bra.s   .start
.loop:
    move.l  (a0,a1.l),d1    ; index in a1
    addq.l  #4,a1           ; done by the EA unit
    add.l   d1,d2
.start:
    dbra.l  d0,.loop
```

## Evidence

| Claim | Source |
|---|---|
| DBRA takes one cycle, as the last instruction of a group, together with other instructions | (G) coding guidelines, fast instructions 4 |
| The loop form with `bra.s` | (G) coding guidelines, rules 4 and 8 |
| DBRA, not SUBQ + BNE | (G, 2026-12-11) |

## When not to use

A loop that ends on data, such as the end of a string, closes with a `bcc`.
