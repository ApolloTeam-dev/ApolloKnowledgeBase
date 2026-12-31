---
title: "68080 user programming model"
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
tags: [68080, registers, programming-model, a8-a15]
related:
  - core/cpu-68080/design-master.md
  - core/cpu-68080/bank-prefix.md
  - core/cpu-68080/prm/integer-unit.md
  - core/cpu-68080/prm/ammx/ammx-format.md
  - core/cpu-68080/prm/fpu-unit.md
sources:
  - "Summary of the core development status, relayed by WDrijver, 2026-12-31"
  - "Gunnar (core developer), 68080 Programming Model and answers on the register names, 2026-12-18 (relayed by WDrijver)"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods (core/cpu-68080/decoder/)"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update dec 2026)"
---

## Summary

The 68080 has four register files: A0-A15 for addresses, D0-D31 for integers,
FP0-FP31 for floating point and V0-V31 for vectors.

## Details

| Registers | Width | Use | How to reach the upper ones |
|---|---|---|---|
| A0-A7 (A7 = SP) | 32 bits | addresses, also as index | |
| A8-A15 | 32 bits | addresses | a few instructions only, see below |
| D0-D31 | 32 bits | integers, counters, masks | D8-D31: the instruction's own AA, BB and CC fields, or BANK ([integer-unit.md](integer-unit.md)) |
| FP0-FP31 | 64 bits | floating point | the new FPU encoding ([fpu-unit.md](fpu-unit.md)) |
| V0-V31 | 128 bits | vectors, block copies | every AMMX instruction ([ammx/ammx-format.md](ammx/ammx-format.md)) |
| PC | 32 bits | program counter | |
| CCR | 8 bits | condition codes, the low byte of SR | |
| ACC0, ACC1 | 48 bits | accumulators | MAAC and its family, MOVEC ([integer/mac.md](integer/mac.md)) |

- The four files are separate: FP8 is not D8, and V0 is not D0 (G).
- D0-D7 are the first eight of D0-D31, and FP0-FP7 the first eight of FP0-FP31
  (G, 2026-12-18).
- Only D0-D7 and A0-A7 can be an index register. D8-D31 never will be (G,
  2026-12-18). An address register is the better index
  ([pointers-and-indexes-in-address-registers.md](../../best-practices/pointers-and-indexes-in-address-registers.md)).
- **Scratch registers** of a function are D0, D1, D8-D31, A0, A1 and A8-A15 (G,
  2026-12-18).

### Names

Older texts and assemblers use other names for the same registers:

| Name | Old name |
|---|---|
| D8-D15 | E0-E7 |
| D16-D23 | E8-E15 |
| D24-D31 | E16-E23 |
| A8-A15 | B0-B7 |

### A8-A15

- **Integer instructions** can't use them in an address mode: `(A8)` does not
  exist there. Copy the address to one of A0-A7 with LEA first.
- **AMMX instructions** can: bit A of word 1 takes the address register from
  A8-A15 (official; seen on a V4 with ADDRSTM, 2026-12-28,
  [ammx/addrstm.md](ammx/addrstm.md)).

The decoder sheet has these forms:

- LEA `<ea>`,A8-A15 and LEA (A8-A15),A0-A7 ([integer/lea-bn.md](integer/lea-bn.md));
- ADDQ and SUBQ ([integer/addq-bn.md](integer/addq-bn.md));
- CMP.L with a data register ([integer/cmp-bn.md](integer/cmp-bn.md));
- ADDRSTM and ADDRLDM, to save and restore them ([ammx/addrstm.md](ammx/addrstm.md)).

BANK does not reach them. The manual also has MOVE.L and MOVEA.L for A8-A15. The
sheet does not, and the sheet is leading (WDrijver, 2026-12-27): don't use them.
The words of `MOVEA.L (An)+,A8-A15` ($1058-$1E58) are MOVE3Q in the sheet of
2026-12-28 (G): code that still has them writes to memory and loads no register.

## Differences from AmigaOS / AROS / 68060

- The 68000-68060 have D0-D7 and A0-A7, and the FPU has FP0-FP7 of 80 bits.

## Do / Don't

- DO use all 32 data registers before you use the stack
  ([use-all-32-registers.md](../../best-practices/use-all-32-registers.md)).
- DO keep addresses in A8-A15 when A0-A7 are full, instead of on the stack.
- DON'T use D8-D31 as an index register (G).
