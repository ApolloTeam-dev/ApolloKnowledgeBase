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
  - core/best-practices/use-all-32-registers.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines, draft (2026-11-03)"
  - "Gunnar (core developer), answers on the guidelines, 2026-11-24"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), rule 8"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods for development Core 12889, retrieved 2026-12-05 (core/cpu-68080/decoder/3dnow.md and fpu.md)"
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
- **Which instructions reach the 32 registers, on Core 12889** (the decoder
  sheet for development Core 12889, [decoder/3dnow.md](decoder/3dnow.md)):
  - The three-operand FPU forms in the AMMX encoding (the sheet's "3DNOW":
    LOAD, LOADi, FADD, FSUB, FSUBR, FMUL, FDIV, FSQRT, FNEG, FABS, FCMP,
    FRECI) are implemented. Their register fields are 4 bits wide plus a
    bank bit (B, D), which gives 32 register numbers: FP0–FP7 and E0–E23
    (see [prm/fpu-unit.md](prm/fpu-unit.md)).
  - The classic F-line FPU instructions ([decoder/fpu.md](decoder/fpu.md))
    have 3-bit register fields, so they reach FP0–FP7 only.
  - The sheet gives encodings, not semantics: the bank-bit reading is taken
    from the field layout, and whether these forms are scalar or packed is
    not documented.
- This settles Gunnar's earlier statement (G, 2026-11-24) that current cores
  have FP0–FP7 and later cores give the FPU all 32 registers: on Core 12889
  normal 68K FPU code still has FP0–FP7, and the 32 registers are reached
  through the three-operand forms.

## Differences from AmigaOS / AROS / 68060

- The 68881/68882 are not pipelined. The 68080 FPU is, so independent chains
  in flight keep it busy.

## Do / Don't

- DO unroll FPU code into independent chains to cover the latency (G).
- DO spread those chains over the FPU registers (G, guidelines rule 8): on
  Core 12889 use the three-operand forms to reach E0–E23; classic FPU
  instructions see FP0–FP7 only.
- DO always use the new FPU encoding (the three-operand forms) for FPU code,
  not the old FPU instructions (G, 2026-12-26), where the target core has it:
  see [use-all-32-registers.md](../best-practices/use-all-32-registers.md).
- DON'T assume the three-operand forms on an older core: the knowledge base
  has them only from the decoder sheets of Core 12883 and Core 12889.
