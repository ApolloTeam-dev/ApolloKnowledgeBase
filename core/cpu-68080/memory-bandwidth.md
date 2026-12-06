---
title: Memory bandwidth on Core 12893
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured, other]
measured_on: "Core 12893"
components: [cpu-68080]
applies_to:
  core: "Core 12893"
  os: [any]
tags: [68080, memory, bandwidth, copy, fill, move16, ammx, store, load, alignment, cache, hot, cold]
related:
  - core/cpu-68080/caches-and-memory.md
  - core/cpu-68080/coding-guidelines.md
  - core/cpu-68080/new-instructions-core-12893.md
  - core/cpu-68080/ammx-throughput.md
  - core/cpu-68080/prm/integer/move16.md
sources:
  - "ApolloOS-Port test/tools/MemBench.c (ad427634), V4 Unicorn, Core 12893, ApolloOS R9.9-RC04, two runs, every result checked, 2026-12-06"
  - "Gunnar (core developer): the misaligned STORE cost measured on Core 12893 is not expected, relayed by WDrijver, 2026-12-06"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), rules 4 and 9"
  - "Flype44, AMMX and 68080 notes from his V4 work (hypotheses on copy, fill and composition bandwidth, re-measured here), 2026-11/12"
---

## Summary

On Core 12893 MOVE16 is the fastest way to copy memory, a fill (writes
only) runs about twice as fast as any copy, and a misaligned 8-byte STORE
costs 1.5 times an aligned one, while a misaligned LOAD is free (M). Every
figure depends on whether the data is in the cache: measure hot and cold.

## Details

### Method (M)

`MemBench` (ApolloOS-Port): one loop per variant, 32 bytes written per
DBF, cycles by the 68080 clock counter (`MOVEC CCC`), interrupts off, the
minimum of 9 runs after one untimed run, every result checked byte for
byte. Hot: 4 KB, the same buffers every run. Cold: 1 MB buffers, four of
them per run, more than the caches hold, and 1 MB of other data read
before each run. B/cycle = bytes written per clock cycle. Two runs gave
the same figures within 4 %.

| Variant | Loop body (32 bytes) | Hot 4 KB, B/cycle | Cold 1 MB, B/cycle |
|---|---|---|---|
| Copy, MOVE16 | 2x `MOVE16 (A0)+,(A1)+` | 6.15 | 3.69-3.76 |
| Copy, AMMX | 4x `LOAD (A0)+,En`, 4x `STORE En,(A1)+` | 3.90 | 3.50-3.59 |
| Copy, MOVE.L | 8x `MOVE.L (A0)+,(A1)+` | 3.47 | 3.17-3.30 |
| Fill, AMMX | 4x `STORE E0,(A1)+` | 7.59 | 7.86-7.87 |
| 3 reads + 1 write | 4x `LOAD`, `PADDUSB (A2)+`, `PADDUSB (A3)+`, `STORE` | 1.57 | 0.53 |

- The composition writes 0.53 B/cycle cold, but moves 4 times as many
  bytes: 2.1 B/cycle of total traffic.
- A fill is write-only and runs at about 8 B/cycle, hot or cold: twice
  the speed of the best cold copy.

### Alignment (M)

64 KB, hot, cycles per call:

| Access | Aligned | Misaligned | Factor |
|---|---|---|---|
| `STORE` fill, destination offset 1-7 | 8239-8260 | 12314 (every offset 1-7) | 1.5 |
| AMMX copy, source offset 3 (misaligned LOAD) | 16429-16435 | 16414-16433 | 1.0 |
| AMMX copy, destination offset 3 (misaligned STORE) | 16429-16435 | 18480-18486 | 1.12 |

The coding guidelines say misaligned reads and writes are free (G, rule
9, stated for Core 12889). On Core 12893 that holds for reads. The write
cost is not what the core developer expects (G, 2026-12-06): treat it as a
property of this core that may change, and measure again on a new core.

### Clearing

Clearing with CLR16 is measured on the same core in
[new-instructions-core-12893.md](new-instructions-core-12893.md)
("Speed of clearing memory").

## Differences from AmigaOS / AROS / 68060

- On the 68040/060 MOVE16 is a cache-line copy for aligned buffers; on the
  68080 it needs no alignment ([prm/integer/move16.md](prm/integer/move16.md))
  and is the fastest copy measured, hot and cold.
- A copy loop that is fast in a repeated benchmark can be slow in a
  program: MOVE16 drops from 6.15 to about 3.7 B/cycle once the data is not
  in the cache.

## Do / Don't

- DO copy memory with `MOVE16 (Ax)+,(Ay)+`, as the coding guidelines say (G,
  rule 4, [coding-guidelines.md](coding-guidelines.md)); it beats AMMX
  LOAD/STORE and MOVE.L on Core 12893 (M).
- DO measure a memory loop hot (a small buffer used again) and cold
  (buffers larger than the caches): the two differ by up to 3x (M).
- DO align the destination of AMMX stores to 8 bytes on Core 12893 (M);
  the source may stay misaligned.
- DON'T plan a bandwidth budget from hot figures when the real data streams
  through memory.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Copy, fill and composition rates in the tables | (M) | Core 12893 | MemBench, two runs, results checked |
| Misaligned STORE 1.5x, misaligned LOAD free | (M) | Core 12893 | MemBench |
| The misaligned STORE cost is not expected | (G) 2026-12-06 | Core 12893 | core developer, relayed by WDrijver |
| Use MOVE16 for memory copies | (G) | - | coding guidelines rule 4 |
