---
title: Read memory densely and in order; keep random-access data small
type: best-practice
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, cache, prefetch, tables, random-access]
related:
  - core/cpu-68080/caches-and-memory.md
  - core/pitfalls/touch-misuse.md
  - core/pitfalls/alu-to-ea-bubble.md
  - core/best-practices/one-stream-per-loop.md
  - core/best-practices/compute-without-tables.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rule 16), 5.2 and 12"
  - "Gunnar (core developer), Simply 68080 coding guidelines, draft (2026-11-03)"
  - "Gunnar (core developer), answers to questions on the guidelines, 2026-11-03"
  - "Gunnar (core developer), Simply 68080 coding guidelines, version of 2026-11-23"
  - "Gunnar (core developer), answers on the guidelines, 2026-11-24"
  - "Gunnar (core developer), addition to the coding guidelines: Optimise code for streaming, relayed by WDrijver, 2026-12-13"
  - "Gunnar (core developer), addition to the coding guidelines: Second addition: minimal instructions, no tables, relayed by WDrijver, 2026-12-26"
---

## Goal

Memory throughput: the prefetcher predicts increasing addresses best, and
random access is very bad (G).

## Technique

- Read every word of the data, in address order, through `(An)+`. The
  prefetcher predicts increasing addresses best; `-(An)` is less good, and
  random access (pointer chasing) is very bad (G).
- Read one stream at a time where you can: several streams in parallel, such
  as comparing two memory regions, can confuse the prefetcher (G).
  For copies and clears of several regions, give each region its own loop
  and run the loops one after the other (G, 2026-12-13; see
  [one-stream-per-loop.md](one-stream-per-loop.md)).
- Put data that is used together in the same 64-byte line.
- Don't use a table in memory for what instructions can compute (G,
  2026-12-26); MUL and DIV beat a table. For a function that is costly in
  hardware too, such as SIN, a table makes sense (G, 2026-11-03 and
  2026-12-26). Any other table is a red flag to report; see
  [compute-without-tables.md](compute-without-tables.md). Keep the tables
  you do use small and hot: a typical table miss costs about 16 cycles of
  stall (G, 2026-11-24), so 10 cycles of arithmetic can beat a table
  access (G, 2026-11-23).
- Use `touch d8(An,Dn)` only for random accesses, never on a sequential
  stream, and only on a core that has TOUCH: development Core 12889 does not
  (see [touch-misuse.md](../pitfalls/touch-misuse.md)).
- A loop that keeps its counter or accumulator in memory with
  read-modify-write: Gunnar expects it to run at about 1 iteration per cycle
  (G).
- Write in address order too. The cache is write-through with write
  combining: the CPU collects writes for a few cycles and combines them into
  16-byte chunks before committing them, which makes memclr and memcopy
  loops efficient (G, 2026-11-23).

## Evidence

| Variant | Measurement | Core | Test setup |
|---|---|---|---|
| Table against computation | Compute anything that takes 16 cycles or less | any | Statement (G, 2026-11-03) |

## When not to use

No limits known beyond the core developer's statements above.
