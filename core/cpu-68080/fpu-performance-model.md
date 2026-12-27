---
title: 68080 FPU performance model
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, fpu, latency, throughput, scheduling, unrolling]
related:
  - core/cpu-68080/prm/fpu-unit.md
  - core/cpu-68080/prm/fpu/fpu-format.md
  - core/best-practices/use-all-32-registers.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
---

## Summary

The FPU runs in parallel with the integer units. FADD and FMUL have about 6 cycles
latency: unroll FPU loops and use the 32 registers to cover it (G).

## Details

- Expect 6 cycles latency for FADD and FMUL (G, coding guidelines).
- "Try to unroll FPU code to avoid the latency. You have 32 FPU register. Use them
  to avoid latency." (G)
- This is the exception to the rule not to unroll: integer loops gain nothing from
  it ([code-size-and-placement.md](../best-practices/code-size-and-placement.md)).
- Always use the new FPU encoding, which reaches FP0-FP31 and has three operands
  (G, 2026-12-26): [fpu-format.md](prm/fpu/fpu-format.md). The old FPU instructions
  reach FP0-FP7 only.

## Differences from AmigaOS / AROS / 68060

- The 68881 and 68882 finish one operation before the next one starts. On the 68080
  independent operations overlap.

## Do / Don't

- DO split a sum or product over several registers, and combine them at the end.
- DON'T use the result of an FADD or FMUL in the next instruction in a hot loop.
