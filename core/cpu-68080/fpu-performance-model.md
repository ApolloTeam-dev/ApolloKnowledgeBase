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
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines, draft (2026-11-03)"
  - "Gunnar (core developer), answers on the guidelines, 2026-11-24"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), rule 8"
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
- **Conflict:** on 2026-11-24 Gunnar said that current cores have the 8 FPU
  registers of the 68K (FP0–FP7), with normal 68K FPU code, and that later
  cores will let the FPU use all 32 registers (G, 2026-11-24). The published
  guidelines name no core and prevail. Using a register that the core does
  not have is an error, not a slowdown: use FP8 and up only when it is
  confirmed that the target core has them; FP0–FP7 code runs on every core.
  The question which core gives the FPU 32 registers is open with Gunnar.

## Differences from AmigaOS / AROS / 68060

- The 68881/68882 are not pipelined. The 68080 FPU is, so independent chains
  in flight keep it busy.

## Do / Don't

- DO unroll FPU code into independent chains to cover the latency (G).
- DO spread those chains over the FPU registers (G, guidelines rule 8); use
  FP8 and up only on a core confirmed to have them.
