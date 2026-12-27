---
title: "68080 address modes: ea, nea and vea"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, ea, nea, vea, addressing]
related:
  - core/cpu-68080/prm/ammx/ammx-format.md
  - core/cpu-68080/prm/fpu/fpu-format.md
  - core/cpu-68080/decoder-reading-rules.md
sources:
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods (core/cpu-68080/decoder/)"
  - "Gunnar (core developer), answers on the new instructions, 2026-12-04 and 2026-12-11 (relayed by WDrijver)"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update dec 2026)"
---

## Summary

`<ea>` is the 68020 effective address. The new integer instructions take
`<nea>`, which also reaches D8-D31. AMMX and the new FPU encoding use the same
modes for memory, but give mode 000 another meaning.

## Details

| Operand | Used by | Memory modes | Mode 000 | Mode 001 |
|---|---|---|---|---|
| `<ea>` | old integer instructions | all of the 68020 | D0-D7 (D8-D31 with BANK) | A0-A7 |
| `<nea>` | new integer instructions | all except double-indirect `([...])` (G, 2026-12-04) | D0-D31, with `AA` as the upper two bits | A0-A7, where the instruction allows it |
| `<vea>` | AMMX | see [ammx/ammx-format.md](ammx/ammx-format.md) | see there | see there |
| `<ea>` of the FPU | new FPU encoding | see [fpu/fpu-format.md](fpu/fpu-format.md) | D0-D7 only | |

MOVE8, MOVE16 and their masked and counted forms are the exception: they are
written with `<nea>`, but mode 000 is one of V0-V31
([integer/move16.md](integer/move16.md)).

The memory modes of the 68020:

- `(An)`, `(An)+`, `-(An)`, `(d16,An)`
- `(d8,An,Xn*Scale)`, `(bd,An,Xn*Scale)`
- `(d16,PC)`, `(d8,PC,Xn*Scale)`, `(bd,PC,Xn*Scale)`
- `(xxx).W`, `(xxx).L`, `#imm`
- `([bd,An,Xn*Scale],od)`, `([bd,An],Xn*Scale,od)`: slow, see
  [double-memory-indirect.md](../../pitfalls/double-memory-indirect.md)

`Xn` is one of D0-D7 and A0-A7. `(An)+` and `-(An)` step by the size of the
access, so by 16 for MOVE16.

## Differences from AmigaOS / AROS / 68060

- `<ea>` is the 68020 set. `<nea>` and `<vea>` are new on the 68080.

## Do / Don't

- DO look on the page of an instruction which modes it takes.
- DON'T use D8-D31 as the index register (G, 2026-12-18).
