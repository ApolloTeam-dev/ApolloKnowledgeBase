---
title: Read memory in order; avoid random access
type: best-practice
owner: TuKo1982
status: draft
origin: ai-assisted
basis: [core-developer, measured]
measured_on: "Core 13083"
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, cache, prefetch, tables, random-access, streaming]
related:
  - core/cpu-68080/caches-and-memory.md
  - core/pitfalls/alu-to-ea-bubble.md
  - core/best-practices/one-stream-per-loop.md
  - core/best-practices/compute-without-tables.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "Cycle and result tests on a V4 UniCorn, core 13083, cycle counter CCC, 2026-12-31"
---

## Goal

Memory throughput: the prefetcher removes the memory latency of a stream, and can't
help random access (G).

## Technique

- Read through `(An)+`, in address order. `-(An)` is less good, and following
  pointers through memory is very bad (G).
- Use one stream at a time where you can. For copies and clears, see
  [one-stream-per-loop.md](one-stream-per-loop.md) (G).
- Lay out data in the order in which you read it. Data that is used together
  belongs in the same 64-byte line.
- Write in address order too: the core combines writes into 16-byte chunks (G).
- Don't align pointers for copies below 1 KB: a simple copy loop is best (G).
- Don't use a table for what instructions can compute: a miss costs around 16
  cycles (G), see [compute-without-tables.md](compute-without-tables.md).
- Copy with MOVE16, clear with CLR8 and CLR16 (G, guidelines for AI). Both work at
  every address, and leave the condition codes alone (M). Cycles per loop turn, data in
  the cache, loop included (M):

  | Bytes | `move.l` | MOVE16 | `clr.l` | CLR16 |
  |---|---|---|---|---|
  | 16 | 10 | 4 | 5 | 2 |
  | 32 | 18 | 6-7 | 9 | 3-4.4 |
  | 64 | 34 | 10-11 | 17 | 5.9-8.3 |

- Reading data back right after writing it takes the gain away: writing 16 bytes,
  copying them and reading the copy takes 18 cycles either way (M).

## Evidence

| Claim | Source |
|---|---|
| Streams, prefetching, misses, write combining, alignment | (G) coding guidelines, rule 9 |
| The table, and the copy that is read back | (M), Core 13083, cycle counter, source and destination at four different offsets |
| Every address | (M), Core 13083, 528 checks of MOVE16 and CLR16 |

## When not to use

No limits known beyond the core developer's statements above.
