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
  - core/best-practices/fpu-schedule-by-completion-slot.md
  - core/best-practices/fpu-when-it-pays.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines, draft (2026-11-03)"
  - "Gunnar (core developer), answers on the guidelines, 2026-11-24"
---

## Summary

The 68080 FPU is pipelined. Expect about 6 cycles latency for fadd and fmul,
and unroll FPU code to cover it (G).

## Details

- Gunnar's rule (G): **a pipelined unit showing more than 1 cycle per
  instruction means the schedule is wrong.**
- Gunnar's rule of thumb (G): expect about 6 cycles latency for fadd and
  fmul, and unroll FPU code to cover it.
- Current cores have the 8 FPU registers of the 68K (FP0–FP7), and FPU code
  is normal 68K code. Later cores will let the FPU use all 32 registers
  (G, 2026-11-24). This corrects an earlier note here that FPU work could
  use FP0–FP7 and E0–E23.

## Differences from AmigaOS / AROS / 68060

- The 68881/68882 are not pipelined. The 68080 FPU is, so independent chains
  in flight keep it busy.

## Do / Don't

- DO unroll FPU code into independent chains to cover the latency (G).
