---
title: Keep work variables in registers, not in memory
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, registers, data-cache, memory, throughput]
related:
  - core/cpu-68080/execution-units.md
  - core/cpu-68080/superscalar-issue.md
  - core/cpu-68080/bank-prefix.md
  - core/best-practices/use-all-32-registers.md
  - core/best-practices/pointers-and-indexes-in-address-registers.md
  - core/best-practices/memory-access-patterns.md
sources:
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), answers to Willem's questions on the coding guidelines, 2026-12-11 (relayed by WDrijver), answer 2"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), rule 9"
---

## Goal

Speed: do not let the data cache, which serves one read and one write per
cycle, limit a loop that the register file could run at full width.

## Technique

Always keep work variables in registers (G, 2026-12-11). Gunnar's answer,
verbatim:

```text
The CPU can do several writes to register each cycle (4-6 max)
And it can do MANY reads from register each cycle (8-12)
while it can only do 1 READ from Dcache and 1 Write.
Therefore you want ALWAYS to keep work variables in register
this is a general coding concept valid for ALL CPUs
```

| Path | Per cycle (G, 2026-12-11) |
|---|---|
| Register writes | 4 to 6 at most |
| Register reads | 8 to 12 |
| Data cache | 1 read and 1 write |

So the one-data-cache-access limit is the right explanation, seen from the
other side: the register file has several times the bandwidth of the data
cache. Every work variable kept in memory competes for the single read and
the single write per cycle; in registers, many instructions per cycle can
read and write it.

- Load a value once before the loop, work on it in a register, and store
  it once after the loop.
- Counters, sums, flags and temporaries of a loop belong in registers, not
  in a variable in memory or on the stack.
- The 68080 has D0–D31 for ALU work (old
  instructions reach D8–D31 through the BANK prefix, which costs no speed,
  see [use-all-32-registers.md](use-all-32-registers.md)): use them before
  spilling to memory.
- For C code, check that GCC keeps hot variables in registers (no
  `volatile`, no address taken of a loop variable).

Wrong, a sum in memory:

```asm
.loop:
    move.l  (a0)+,d1
    add.l   d1,sum          ; one read and one write of the data cache
    dbra.l  d0,.loop
```

Right, the sum in a register:

```asm
    move.l  sum,d2
.loop:
    add.l   (a0)+,d2        ; one data cache read per iteration
    dbra.l  d0,.loop
    move.l  d2,sum
```

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Register file: 4–6 writes and 8–12 reads per cycle; data cache: 1 read and 1 write per cycle; always keep work variables in registers | (G) | any | Answer to "Is the one-data-cache-access limit the right explanation for keeping values in registers?", 2026-12-11 |
| One data cache read is free per cycle (cache hit) | (G) | any | Coding guidelines, rule 9 |

## When not to use

No exceptions: Gunnar calls it a general coding concept valid for all CPUs
(G, 2026-12-11).
