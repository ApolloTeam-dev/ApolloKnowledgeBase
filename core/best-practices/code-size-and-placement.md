---
title: Keep hot code small and in one place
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
tags: [68080, icache, unrolling, code-size, placement]
related:
  - core/cpu-68080/caches-and-memory.md
  - core/best-practices/close-loops-with-dbra.md
  - core/best-practices/fewer-and-shorter-instructions.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
---

## Goal

Speed of the whole program: small code fills fewer groups and stays in the
instruction cache.

## Technique

- **Don't unroll integer loops** (G). Most integer instructions take one cycle and
  `dbra` is nearly free, so there is no latency to hide.
- **For big copies, unroll a little at most** (G): 4 x `move.l (a0)+,(a1)+`
  (16 bytes) or 2 x `move16 (a0)+,(a1)+` (32 bytes) per turn, and not much more.
- **FPU loops are the exception** (G): unroll them to cover the latency
  ([fpu-performance-model.md](../cpu-68080/fpu-performance-model.md)).
- **Keep code and data apart** (G). Code and read-only constants may share a 4 KB
  page in two blocks, such as 2 KB of code and then 2 KB of constants. Many small
  pieces in turn are bad.
- **Never put writable data in a code page** (G).
- **Walk memory with `(An)+`** instead of `d16(An)` where you can: it is shorter
  and moves the pointer for free (G).

## Evidence

| Claim | Source |
|---|---|
| No unrolling, limited unrolling for copies | (G) coding guidelines, rule 4 |
| Code and constants in two blocks, no writable data in a code page | (G) coding guidelines, rule 5 |
| Unroll FPU code | (G) coding guidelines, rule 8 (FPU) |
| `(An)+` instead of `d16(An)` | (G) coding guidelines, rule 2 |

## When not to use

FPU loops, see above.
