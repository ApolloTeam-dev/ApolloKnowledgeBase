---
title: "68080 caches and memory: lines, streaming, misses, alignment"
type: reference
owner: TuKo1982
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, cache, icache, line-size, prefetch, alignment, miss, write-combining]
related:
  - core/best-practices/memory-access-patterns.md
  - core/best-practices/one-stream-per-loop.md
  - core/best-practices/code-size-and-placement.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "Gunnar (core developer), answer about the instruction cache, relayed by WDrijver, 2026-12-30"
---

## Summary

Cache lines are 64 bytes. The data cache does one read and one write per cycle, at
any alignment, for free. A miss costs about 16 cycles, and the prefetcher removes
it for one stream of increasing addresses (G). The instruction cache is 1-way, so
code at two addresses a multiple of 32 KB apart shares one place in it (G,
2026-12-30).

## Details

All facts are from the coding guidelines (G), except the instruction cache
(G, 2026-12-30).

### Per cycle

- 1 read from the data cache, up to 16 bytes, free when it hits the cache.
- 1 write to memory.

### Alignment

- Every instruction reads and writes at any address without a penalty, MOVE16
  included. A read may span two cache lines.
- Don't add alignment code to copies smaller than 1 KB.

### Reads and prefetching

- Reads with increasing addresses, `(An)+`, start the prefetcher. A normal memory
  copy is predicted reliably, and its memory latency disappears.
- `-(An)` is less good. Random access (following pointers) is very bad.
- The streaming unit predicts one stream well. Several streams at once can confuse
  it.
- A cache miss stalls for around 16 cycles.

### Writes

- The data cache is write-through.
- The core collects writes for a few cycles, combines them into 16-byte chunks and
  then sends them to memory. That makes clear and copy loops efficient.

### Instruction cache

- It is 32 KB and 1-way (direct mapped): every address has exactly one place, given
  by the address modulo 32 KB.
- Two pieces of code that run in turn and share a place push each other out, and
  are fetched from memory again every time. This happens even when the two are small
  and the rest of the cache is unused.
- What to do about it:
  [code-size-and-placement.md](../best-practices/code-size-and-placement.md).
- Planned by the core developer, after the first official 128-bit core: a 2-way
  instruction cache, instruction prefetching in the background, and early
  predecoding of the instruction size, which makes misses cheaper.

## Differences from AmigaOS / AROS / 68060

- The 68040 and 68060 have cache lines of 16 bytes, and their MOVE16 needs
  aligned addresses.

## Do / Don't

- DO read memory in address order with `(An)+`.
- DON'T align pointers for speed.
- DON'T use a table for what instructions can compute
  ([compute-without-tables.md](../best-practices/compute-without-tables.md)).
