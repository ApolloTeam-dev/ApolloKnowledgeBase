---
title: "68080 instruction timing"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [official]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, timing, cycles]
related:
  - core/cpu-68080/fpu-performance-model.md
  - core/cpu-68080/superscalar-issue.md
  - core/cpu-68080/performance-counters.md
sources:
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update dec 2026)"
---

## Summary

Integer and AMMX instructions normally take 1 cycle. These are the exceptions.

## Details

The numbers are from the manual. They are not confirmed for Core 12991: measure
when it matters ([performance-counters.md](../performance-counters.md)).

| Instruction | Cycles |
|---|---|
| MUL | 2 or 3 |
| DIV | less than 18 |
| MOVE16 of the 68040 | 4 |
| MOVEM.L with n registers | 1 + n/2 |
| JMP, JSR | 1; 4 with a calculated address, such as `jsr -6(a6)` |
| Double-indirect address `([d16,An],Dn*s,d16)` | about 4 more |

All other address modes are free. The FPU has its own page,
[fpu-performance-model.md](../fpu-performance-model.md).

## Differences from AmigaOS / AROS / 68060

- The counts differ from those of the 68060: don't reuse its timing tables.

## Do / Don't

- DO put independent instructions behind a slow one.
