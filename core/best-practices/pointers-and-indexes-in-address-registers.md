---
title: Pointers and indexes in An, work variables in Dn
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
tags: [68080, registers, addressing, index, ea-unit, alu]
related:
  - core/cpu-68080/execution-units.md
  - core/pitfalls/alu-to-ea-bubble.md
  - core/best-practices/keep-work-variables-in-registers.md
  - core/best-practices/close-loops-with-dbra.md
sources:
  - "Gunnar (core developer), answers to Willem's questions on the coding guidelines, 2026-12-11 (relayed by WDrijver), answer 1"
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
---

## Goal

Speed: no address waits for the result of an ALU.

## Technique

A rule for all 68080 code (G, 2026-12-11). The core developer's words:

```text
Address register are there for holding pointers
Always use A-register for pointer .. You can also use Address register for INDEX ...  Avoid using DataRegister  for INDEX!!!
D register are there for holding work variables of ALU operations. MUL/ ADD/ AND/ OR// DIV /SHIFT ...
```

| What | Register |
|---|---|
| Pointer | An |
| Index of `(d8,An,Xn)` | An, stepped with `addq`, `adda` or `lea` |
| Operands and results of calculations | Dn |
| Loop counter for `dbra` | Dn |

The EA units own the address registers and the ALUs own the data registers. A data
register in an address makes the EA unit wait for the ALU
([alu-to-ea-bubble.md](../pitfalls/alu-to-ea-bubble.md)).

```asm
; not good: a data register as index
    bra.s   .start
.loop:
    move.l  (a0,d1.l),d2
    addq.l  #4,d1           ; the ALU steps the index
    add.l   d2,d3
.start:
    dbra.l  d0,.loop

; good: an address register as index
    bra.s   .start2
.loop2:
    move.l  (a0,a1.l),d2
    addq.l  #4,a1           ; the EA unit steps the index
    add.l   d2,d3
.start2:
    dbra.l  d0,.loop2
```

When the index only goes forward, `move.l (a0)+,d2` is simpler still.

An index that needs a calculation (a hash, a value from the data): compute it in Dn,
move it to An and use it at least 2 cycles later (G, coding guidelines rule 6).

## Evidence

| Claim | Source |
|---|---|
| An for pointers and indexes, Dn for calculations | (G, 2026-12-11) |
| A register that the ALU has just written costs 4 cycles instead of 2 when it is used in an address | (G) coding guidelines, rule 6 |

## When not to use

No exceptions known.
