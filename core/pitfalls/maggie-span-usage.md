---
title: Maggie span traps (no cache snoop, one user)
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [source-code]
components: [saga-3d-maggie]
applies_to:
  core: "Core 12847"
  os: [any]
tags: [maggie, 3d, span, cache, arbitration]
related:
  - core/saga-3d-maggie/registers.md
  - core/pitfalls/maggie-span-tail.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 15.7"
---

## Symptom

- The CPU reads stale pixels or depth values from a buffer Maggie has just
  drawn.
- Two programs drawing with Maggie at once spoil each other's spans.

## Cause

- Maggie does not snoop the CPU data cache (SRC): a CPU read of the depth
  buffer or of a target Maggie has just drawn can hit stale cache lines.
- There is one register set. Neither AmigaOS nor maggie.library arbitrates
  between programs; the library's semaphore covers only its own callers
  (SRC).

## Wrong

Reading a Maggie target or the depth buffer with the CPU right after Maggie
drew it, through lines that may still be in the data cache.

## Right

- Make sure the CPU does not read a Maggie target or the depth buffer
  through stale data-cache lines. The guide gives no tested method.
- Let one program at a time use Maggie.

## Detection

Look for CPU reads of Maggie targets or the depth buffer without a cache
flush, and for more than one program using Maggie at once.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Maggie does not snoop the CPU data cache | (SRC) | any | maggie.library source and docs |
| No arbitration between programs | (SRC) | any | Library source |
