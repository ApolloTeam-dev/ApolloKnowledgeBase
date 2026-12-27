---
title: Keep work variables in registers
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
tags: [68080, registers, data-cache, memory, throughput]
related:
  - core/cpu-68080/execution-units.md
  - core/best-practices/use-all-32-registers.md
  - core/best-practices/pointers-and-indexes-in-address-registers.md
  - core/best-practices/memory-access-patterns.md
sources:
  - "Gunnar (core developer), answers to Willem's questions on the coding guidelines, 2026-12-11 (relayed by WDrijver), answer 2"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
---

## Goal

Speed: the data cache does one read and one write per cycle, the registers many
more.

## Technique

"You want ALWAYS to keep work variables in register" (G, 2026-12-11).

| Path | Per cycle |
|---|---|
| Registers | the design is 6 reads and 3 writes by three ALUs (G, 2026-12-26) |
| Data cache | 1 read and 1 write (G) |

- Load a value once before the loop, work on it in a register and store it once
  after the loop.
- Counters, sums and flags belong in registers, not in memory or on the stack.
- There are 32 data registers. Use them before you use the stack
  ([use-all-32-registers.md](use-all-32-registers.md)).
- In C, check that GCC keeps hot variables in registers: no `volatile`, and don't
  take the address of a loop variable.

Not good, a sum in memory:

```asm
    bra.s   .start
.loop:
    move.l  (a0)+,d1
    add.l   d1,sum          ; one read and one write of the data cache
.start:
    dbra.l  d0,.loop
```

Good, the sum in a register:

```asm
    move.l  sum,d2
    bra.s   .start
.loop:
    add.l   (a0)+,d2        ; one read per turn
.start:
    dbra.l  d0,.loop
    move.l  d2,sum
```

## Evidence

| Claim | Source |
|---|---|
| Always keep work variables in registers | (G, 2026-12-11), answer to a question |
| 1 cached read and 1 write per cycle | (G) coding guidelines, rule 9 |
| Three ALUs, 6 register reads and 3 writes per cycle | (G, 2026-12-26) |

## When not to use

No exceptions: "this is a general coding concept valid for ALL CPUs" (G).
