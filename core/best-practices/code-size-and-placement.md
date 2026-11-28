---
title: Keep code small and hot code together; don't unroll by default
type: best-practice
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080, toolchain]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, icache, unrolling, code-size, link-order, placement]
related:
  - core/cpu-68080/core-at-a-glance.md
  - core/best-practices/close-loops-with-dbra.md
  - core/cpu-68080/prm/optimizing.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rules 14-15), 5.3 and 12"
  - "Gunnar (core developer), statements on unrolling and padding, 2026-10-29 and 2026-10-30"
  - "Gunnar (core developer), Simply 68080 coding guidelines, draft (2026-11-03)"
---

## Goal

Speed of the whole program: hot code that stays in the I-cache. Fat code
evicts other code.

## Technique

- **Don't unroll by default** (G): "DBRA is fast and nearly free." "If you
  can loop 512 times, loop 512 times." "10 lines made into 6 KB = big
  mistake."
- **Unroll copies only a little** (G): 4 x `move.l (a0)+,(a1)+` (16 bytes) or
  2 x `move16 (a0)+,(a1)+` (32 bytes) per loop turn, and not much more.
- **Share code** instead of duplicating variants.
- **Keep code and data apart** (G). Code and read-only constants may share a
  4 KB page, in two blocks: 2 KB code, then 2 KB constants is fine. Finely
  interleaved code and constants (20 bytes of code, 16 bytes of constants,
  50 bytes of code, ...) is bad. Never put writable data in a code page (see
  [self-modifying-code-and-caches.md](../pitfalls/self-modifying-code-and-caches.md)).
- **Read memory in address order through `(An)+`** (G). Re-lay tables in the
  order you read them instead of keeping a C layout; `d16(An)` everywhere
  makes code fat.
- **Don't pad code to move it in the I-cache** (G: "a terrible idea"). Tune
  the code for size; if it still does not fit, raise it with the Apollo team
  (for example more I-cache ways in the release core).

## Evidence

No evidence beyond the core developer's statements above.

## When not to use

No limits known beyond the core developer's statements above.
