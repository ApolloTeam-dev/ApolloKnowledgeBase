---
title: Pointers and indexes in address registers, work variables in data registers
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, registers, addressing, index, ea-unit, alu]
related:
  - core/cpu-68080/execution-units.md
  - core/pitfalls/alu-to-ea-bubble.md
  - core/best-practices/keep-work-variables-in-registers.md
  - core/best-practices/close-loops-with-dbra.md
  - core/cpu-68080/coding-guidelines.md
sources:
  - "Gunnar (core developer), answers to Willem's questions on the coding guidelines, 2026-12-11 (relayed by WDrijver), answer 1"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), rule 6"
---

## Goal

Speed: keep the EA units and the ALUs independent of each other, so that no
address waits for an ALU result.

## Technique

This is a general rule for all 68080 code, not a rule for one kind of loop
(G, 2026-12-11). Gunnar's answer, verbatim:

```text
Address register are there for holding pointers
Always use A-register for pointer .. You can also use Address register for INDEX ...  Avoid using DataRegister  for INDEX!!!
D register are there for holding work variables of ALU operations. MUL/ ADD/ AND/ OR// DIV /SHIFT ...
```

So:

- **Pointers always in An** (G).
- **Indexes in An too**: the index of `(d8,An,Xn)` should be an address
  register, stepped with `addq`, `adda` or `lea` (G). Avoid a data
  register as index (G).
- **Work variables of ALU operations in Dn**: the operands and results of
  `mul`, `add`, `and`, `or`, `div`, the shifts and so on (G).
- **Loop counters in Dn**, for `dbra`/`dbra.l` (G, coding guidelines rule
  6; see [close-loops-with-dbra.md](close-loops-with-dbra.md)).

The reason is the split of the core: the EA units own the address
registers, the ALUs own the data registers (G, see
[execution-units.md](../cpu-68080/execution-units.md)). A data register used
for addressing makes the EA unit wait for the ALU, the
[ALU-to-EA bubble](../pitfalls/alu-to-ea-bubble.md).

Wrong, a data register as index:

```asm
.loop:
    move.l  (a0,d1.l),d2    ; index in d1: avoid
    addq.l  #4,d1           ; ALU steps the index
    add.l   d2,d3
    dbra.l  d0,.loop
```

Right, the index in an address register:

```asm
.loop:
    move.l  (a0,a1.l),d2    ; index in a1
    addq.l  #4,a1           ; EA unit steps the index
    add.l   d2,d3           ; ALU work in data registers
    dbra.l  d0,.loop        ; counter in a data register
```

Simpler still when the index only walks forward: `move.l (a0)+,d2`.

When an index has to be computed with ALU operations (a hash, a lookup
from a data value), compute it in Dn, move it to An well before the access
(at least 2 cycles earlier, G, coding guidelines rule 6), and address
through the An.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Always use An for pointers; An may also hold an index; avoid Dn as index; Dn holds the work variables of ALU operations | (G) | any | Answer to "Does pointers in address registers hold on loops that aren't a sieve?", 2026-12-11 |
| A Dn written by the ALU and used for addressing costs a bubble (4 cycles instead of 2) | (G) | any | Coding guidelines, rule 6 |

## When not to use

No exceptions known. Where register pressure forces a Dn index, keep the
last ALU write to it at least 2 cycles before the access (G).
