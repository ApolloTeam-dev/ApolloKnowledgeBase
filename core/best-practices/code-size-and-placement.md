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
  - "Gunnar (core developer), answer about the instruction cache, relayed by WDrijver, 2026-12-30"
  - "WDrijver, ApolloOS R10 development, RAM: speed of two ROMs, each at two positions, 2026-12-31"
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
- **Keep functions that run in turn from sharing a place in the instruction cache.**
  The cache is 32 KB and 1-way, so two functions a multiple of 32 KB apart push each
  other out ([caches-and-memory.md](../cpu-68080/caches-and-memory.md)). In a program
  with more than 32 KB of code:
  - put the busy functions next to each other, together under 32 KB. The linker
    places object files in the order in which they are named;
  - check the link map: two busy functions in the same code hunk collide when their
    addresses modulo `$8000` overlap. The load address doesn't change that, because
    it moves both by the same amount.
- **Compare speeds with this in mind.** A change that makes code longer or shorter
  moves everything behind it, and can make a large program faster or slower by
  itself. To time a change to an instruction, keep all functions at the same address.
  For an OS ROM or another large program, measure each version at several offsets,
  for example with all code moved by 1 KB and by 5 KB, before you blame the compiler
  or a change in the source.
- **Walk memory with `(An)+`** instead of `d16(An)` where you can: it is shorter
  and moves the pointer for free (G).

## Evidence

| Claim | Source |
|---|---|
| No unrolling, limited unrolling for copies | (G) coding guidelines, rule 4 |
| Code and constants in two blocks, no writable data in a code page | (G) coding guidelines, rule 5 |
| The instruction cache is 1-way, which explains collisions 32 KB apart | (G, 2026-12-30) |
| Position alone changes speed. RAM: files in 64 KB blocks, two ApolloOS R10 ROMs, only the main code moved: by 1 KB, write 39.6 to 46.3 MB/s and read 36.7 to 43.4 MB/s; by 5 KB, write 47.8 to 57.4 MB/s and read 40.3 to 46.4 MB/s | measured on a V4 with a beta core later than 13062, 2026-12-31 |
| Unroll FPU code | (G) coding guidelines, rule 8 (FPU) |
| `(An)+` instead of `d16(An)` | (G) coding guidelines, rule 2 |

## When not to use

- FPU loops: unroll them, see above.
- Placing functions by hand: not for programs whose code fits in 32 KB, nor before a
  profile shows which functions are busy.
