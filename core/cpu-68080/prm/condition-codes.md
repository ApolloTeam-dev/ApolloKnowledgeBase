---
title: "68080 condition codes"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [official]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, condition-codes, ccr]
related:
  - core/cpu-68080/prm/ammx/ammx-format.md
  - core/cpu-68080/prm/fpu/fpu-format.md
sources:
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update dec 2026)"
---

## Summary

Integer instructions set the CCR, except when an address register is the
destination. The FPU has its own condition codes. AMMX instructions set none.

## Details

- The FPU instructions that set the FP condition codes are listed in
  [fpu/fpu-format.md](fpu/fpu-format.md).
- CLR8, CLR16, MOVE8, MOVE16 and PERM leave the CCR alone. The page of each
  instruction says what it does.

## Differences from AmigaOS / AROS / 68060

- The rule for address registers is that of the 68000.

## Do / Don't

- DON'T branch on the CCR after an AMMX instruction.
