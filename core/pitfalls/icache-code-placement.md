---
title: Code 32 KB apart evicts itself in the direct-mapped I-cache
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured]
measured_on: "Core 12893"
components: [cpu-68080]
applies_to:
  core: "Core 12893"
  os: [any]
tags: [68080, icache, direct-mapped, code-placement, link-order, benchmark]
related:
  - core/best-practices/code-size-and-placement.md
  - core/cpu-68080/core-at-a-glance.md
sources:
  - "ApolloOS-Port test/tools/ICacheProbe.c (main, 072ef8f5), V4 Unicorn, Core 12893, ApolloOS R9.9-RC04, two runs, 2026-12-06"
  - "Gunnar (core developer), statements on code size, unrolling and padding, 2026-10-29 and 2026-10-30 (core/best-practices/code-size-and-placement.md)"
---

## Symptom

- **The same code gets several times slower after a change elsewhere:**
  nothing on its path changed, but another hot routine moved.
- **The same binary runs at different speeds:** a library loaded at
  another address, even in the same boot, is faster or slower.
- **A before/after benchmark of a small change shows a gain or a loss that
  has nothing to do with the change.**

## Cause

The I-cache of Core 12893 behaves as **32 KB, direct-mapped (1-way)** (M):

- Two routines whose addresses differ by a multiple of 32 KB use the same
  cache sets. Called in turn, each call evicts the other: every call
  misses on all its lines.
- Measured with a 4,098-byte routine (2048 x `ADDQ.L #1,D0`, `RTS`) copied
  to 2 or 3 places and called in turn, interrupts off, minimum of 21 runs:

  | Copies | Cycles per call |
  |---|---|
  | 1 copy, called twice (control) | 2,066 |
  | 2 copies 8 KB apart | 2,066 |
  | 2 copies 16 KB apart | 2,066 |
  | **2 copies 32 KB apart** | **11,800** (5.7x) |
  | 2 copies 32 KB + 2 KB apart (half of each routine collides) | 6,915 |
  | **2 copies 64 KB apart** | **11,795** |
  | 3 copies 8 KB apart | 2,064 |
  | 3 copies 32 KB apart | 11,800 |

- 16 KB apart costs nothing, so a way holds 32 KB. Two copies 32 KB apart
  already evict each other, so there is one way: with two ways only a
  third copy would.
- **Every link shifts code:** a change anywhere moves everything linked
  after it, so which hot routines collide is a matter of luck. A library
  in RAM also lands at a different address on each load.

## Wrong

```c
/* measure once, change something, link, measure again, conclude */
before = cycles_of(build_a);
after  = cycles_of(build_b);    /* build_b: one unrelated function changed */
/* "my change made it 20 % slower" - or faster */
```

## Right

- **Keep the hot code small and together** (G, see
  [code-size-and-placement.md](../best-practices/code-size-and-placement.md)):
  the routines of one hot path, together well under 32 KB, linked next to
  each other, cannot collide with each other.
- **Don't pad code to move it in the cache** (G: "a terrible idea"): order
  the hot code by link order or sections instead.
- **Benchmark a change at more than one placement:** run the old and the
  new build each at two or three load addresses (for a library: load it,
  measure, expunge it, allocate a block of a different size, load it
  again) and compare the ranges, not single numbers.
- **Measure placement on purpose** when a result looks wrong: a probe like
  the one above shows the cost on the running core in a few seconds.

## Detection

- Instruction counters (IEP1/IEP2, see
  [../cpu-68080/performance-counters.md](../cpu-68080/performance-counters.md))
  show the same number of instructions while the cycle counter shows many
  more: the time goes to misses, not to work.
- The same test gives two clearly different results at two load addresses.
- Two hot routines whose addresses are a multiple of 32 KB apart, or close
  to it, in the link map.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| 2 copies 32 KB or 64 KB apart: 5.7x more cycles per call; 8 KB and 16 KB apart: none | (M) | Core 12893 | ApolloOS-Port `C:ICacheProbe`, V4 Unicorn, two runs alike |
| 3 copies 8 KB apart: no extra cycles; 3 copies 32 KB apart: the same 5.7x as 2 copies | (M) | Core 12893 | the same |
| Don't pad code to move it in the I-cache; keep code small | (G) 2026-10-29/30 | - | statements of the core developer |
