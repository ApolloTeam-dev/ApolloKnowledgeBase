---
title: 68080 FPU performance model
type: reference
owner: TuKo1982
status: draft
origin: ai-assisted
basis: [core-developer, measured]
measured_on: "Core 13083"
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
  - "Cycle and result tests on a V4 UniCorn, core 13083, cycle counter CCC, 2026-12-31"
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

### Measured latencies (M)

Cycles until another FPU instruction can use the result. Each value comes from a
chain in which every instruction needs the result of the one before.

| Instruction | Cycles |
|---|---|
| FMUL | 5 |
| FADD, FSUB | 6 |
| FDIV | 9 |
| FSQRT | 10 |
| FINT, FINTRZ | 3 |
| FNEG, FABS, FLOAD, FSTORE | 1 |
| FCMP with a branch on its result, per loop turn | 15 |

- FCMP: up to 10 integer instructions between it and the branch cost no extra time.
- A dot product of 512 doubles, in cycles per element: one sum 7.05, two sums 4.82,
  four sums 5.36. Two sums are the best choice here. For 4 elements, two sums are
  3.6 % slower than one.
- More sums help only when their instructions are interleaved. Two copies one after
  the other are as slow as one.

## Differences from AmigaOS / AROS / 68060

- The 68881 and 68882 finish one operation before the next one starts. On the 68080
  independent operations overlap.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| About 6 cycles latency, unroll, 32 registers | (G) coding guidelines | | |
| The table, the FCMP and the dot product | (M) | Core 13083 | cycle counter, time of 100 more loop turns, lowest of several runs |

## Do / Don't

- DO split a sum or product over several registers, and combine them at the end.
- DON'T use the result of an FADD or FMUL in the next instruction in a hot loop.
