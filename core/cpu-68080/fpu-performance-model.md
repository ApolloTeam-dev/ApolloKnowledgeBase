---
title: 68080 FPU performance model
type: reference
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, fpu, latency, throughput, scheduling, mac]
related:
  - core/cpu-68080/prm/fpu-unit.md
  - core/cpu-68080/prm/fpu/fpu-format.md
  - core/best-practices/use-all-32-registers.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines, draft (2026-11-03)"
  - "Gunnar (core developer), answers on the guidelines, 2026-11-24"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), rule 8"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
---

## Summary

The 68080 FPU is pipelined. Expect about 6 cycles latency for fadd and fmul,
and unroll FPU code to cover it (G).

## Details

- Gunnar's rule (G): **a pipelined unit showing more than 1 cycle per
  instruction means the schedule is wrong.**
- Gunnar's rule of thumb (G): expect about 6 cycles latency for fadd and
  fmul, and unroll FPU code to cover it.
- The coding guidelines (G, rule 8): "You have 32 FPU register. Use them to
  avoid latency." See [coding-guidelines.md](coding-guidelines.md).
- FP0-FP31 are reached with the new FPU encoding
  ([prm/fpu/fpu-format.md](prm/fpu/fpu-format.md)). The old FPU instructions
  reach FP0-FP7 only.

## Differences from AmigaOS / AROS / 68060

- The 68881/68882 are not pipelined. The 68080 FPU is, so independent chains
  in flight keep it busy.

## Do / Don't

- DO unroll FPU code into independent chains to cover the latency (G).
- DO spread those chains over FP0-FP31 (G, guidelines rule 8).
- DO always use the new FPU encoding, not the old FPU instructions (G,
  2026-12-26).
