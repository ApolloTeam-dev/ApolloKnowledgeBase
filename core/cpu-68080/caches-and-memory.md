---
title: 68080 caches and memory access
type: reference
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, cache, line-size, prefetch, alignment, miss]
related:
  - core/cpu-68080/prm/specs.md
  - core/best-practices/memory-access-patterns.md
  - core/pitfalls/touch-misuse.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 5.1 and 5.2"
  - "Gunnar (core developer), answers to questions on the guidelines, 2026-11-03"
  - "Gunnar (core developer), memory controller width, 2026-11-04"
  - "WDrijver (maintainer), same core on every V4 model, 2026-11-04"
  - "Gunnar (core developer), Simply 68080 coding guidelines, version of 2026-11-23"
  - "Gunnar (core developer), answers on the guidelines, 2026-11-24"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), rule 9"
  - "WDrijver (maintainer), misaligned access without penalty applies to Core 12889, 2026-12-05"
---

## Summary

A cache miss loads a 64-byte burst (G). The data cache serves one 8-byte
access per cycle. Misaligned reads that hit the cache are free (official).
The typical miss costs about 16 cycles of stall (G).

## Details

### Streaming and random access

- The prefetcher predicts increasing addresses best; `-(An)` is less good,
  and random access (pointer chasing) is very bad (G).
- Gunnar expects a loop of `add.l #1,memcounter` + `dbra` to run at about 1
  iteration per cycle (G, 2026-11-03).

### What a miss costs (G, 2026-11-03)

There is no single number. A miss loads a 64-byte burst: the memory
latency plus the burst cycles, 4 on a 128-bit bus and 8 on a 64-bit bus.
The memory controller is 128-bit from Core 12600 and 64-bit on older cores
(G, 2026-11-04). On top of that it depends on:

- whether the access hits the same row, page or bank as the last one;
- whether the last access was a read or a write;
- the CPU itself: when it reads and writes at the same time, the write goes
  first;
- other memory users (Copper, Blitter, Maggie, Arne, HDMI), which can be
  served before the CPU.

The memory controller is part of the core, so it is the same on every V4
model that runs the same core (see
[hardware/index.md](../../hardware/index.md)).

The typical miss, to use as the reference, is about 16 cycles of stall (G,
2026-11-24).

Memory-bound timings from a core before 12600 (64-bit controller) are not
comparable with those from Core 12600 and later.

### Alignment

- Alignment is not needed for correctness: misaligned reads that hit the
  cache are free (official).
- The coding guidelines (G, rule 9, [coding-guidelines.md](coding-guidelines.md)):
  misaligned reads and writes have no penalty, a read may span two cache
  lines, writes are combined into 16-byte chunks, and copies under 1 KB need
  no alignment code.
- This applies to Core 12889, the current development core (WDrijver,
  maintainer, 2026-12-05). It replaces Gunnar's earlier "Core 13000+" (G,
  2026-11-24).
- A `.b`/`.w` write into a register also reads its old value: an extra
  dependency. Prefer `.l` or quad register updates.

## Differences from AmigaOS / AROS / 68060

- 64-byte memory bursts instead of 16-byte lines on the 68040/68060. Data
  used together should sit in the same 64-byte line.
- On the 68080 a misaligned read that hits the cache is free (official).

## Do / Don't

- DON'T add alignment code to copies under 1 KB: use a simple loop (G).
- DO read memory densely and in address order (G).
- DON'T chase pointers over large data, or use big lookup tables read at
  random (G).
- DON'T use a table in memory for what instructions can compute; a costly
  function such as SIN may use one, any other table is a red flag to
  report (G, 2026-12-26; see
  [compute-without-tables.md](../best-practices/compute-without-tables.md)).
- DON'T compare memory-bound timings across Core 12600: the memory
  controller doubled from 64 to 128 bits there (G).
