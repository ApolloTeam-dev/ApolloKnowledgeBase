---
title: "New 68080 instructions of Cores 12889-12899: the core developer's notes"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12889-12899"
  os: [any]
tags: [68080, instructions, clr8, clr16, clr32, memset, clear, movs, movz, move2, movex, moviw, move16, move8, ammx, bcc-s-plus, ccr, core-12893, core-12899]
related:
  - core/cpu-68080/new-instructions-core-12883.md
  - core/cpu-68080/decoder/int-0.md
  - core/cpu-68080/isa-notes-measured.md
  - core/saga-registers/system.md
sources:
  - "Gunnar (core developer), answers on CLR8/CLR16, nEA, AA/BB/CC and D, relayed by WDrijver, 2026-12-04"
  - "Gunnar (core developer): MOVE2 is meant to set the same flags as two MOVEs (a write to An sets none), relayed by WDrijver, 2026-12-05"
  - "Gunnar (core developer): CLR8/CLR16 with d16(An) on Core 12889 is a core fault; both it and the MOVE2 flags will be fixed in a future core, relayed by WDrijver, 2026-12-05"
  - "WDrijver, the core number in CORE REVISION ($DFF3EA), 2026-12-04"
  - "Gunnar (core developer): the addressing modes MOVE16 (AMMX) supports today, relayed by WDrijver, 2026-12-06"
  - "Gunnar (core developer): the register of the MOVE16/MOVE8 (AMMX) register forms belongs to the new 128-bit AMMX unit, not a data register; d16(An) is not a supported destination, relayed by WDrijver, 2026-12-11"
  - "Gunnar (core developer), 68080 programming model: A0-A15, D0-D31, FP0-FP31, V0-V31 (128-bit AMMX), relayed by WDrijver, 2026-12-11"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update nov 2026), core/cpu-68080/prm/"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), guidelines for AI rule 6"
---

## Summary

What the core developer says about the new instructions of the decoder
sheets of Cores 12889 to 12899: the field meanings, the addressing modes
MOVE16 (AMMX) supports, the register of the MOVE16/MOVE8 (AMMX) register
forms, and the faults he acknowledged. Measurements on cores older than
Core 12900 were removed (WDrijver, 2026-12-18); measure again on the
current core before relying on a timing or a fixed fault.

## Details

### Field meanings (G, 2026-12-04)

For the `$0E00` forms of [decoder/int-0.md](decoder/int-0.md):

- `nEA`: every effective address except the double-indirect `([...])` modes.
- `-(An)` and `(An)+` step by the size of the access: 8 for CLR8 and
  MOVE2.L, 16 for CLR16.
- `AA` extends the register of the first EA, `BB` extends Reg-B, `CC`
  extends Reg-C (MOVE2 has three register fields A, B and C), to reach all 32
  data registers. For D0-D7 and A0-A7 they are `00`.
- Exception: in MOVE16 (AMMX) and MOVE8 (AMMX) a register-direct EA (mode
  `000`) names one of the 32 128-bit AMMX vector registers V0-V31, not a
  data register (G, 2026-12-11). The numbering V = 8 x AA/BB + register is
  assumed from the rule above, not confirmed.
- `D` is the direction: `0` = memory read, `1` = memory write.

The core number of the running core is in CORE REVISION, `$DFF3EA` (a word;
12893 = `$325D`) (WDrijver, 2026-12-04). A decoder sheet belongs to one core
and a later core can drop an instruction, so test for the exact core numbers
a program was checked on, not for "12893 or higher".

### MOVE16 (AMMX) and MOVE8 (AMMX) (G)

`$0EC0`+nEA, extension `$5400`+EA-B ([decoder/int-0.md](decoder/int-0.md)),
16 bytes. The Core 12899 decoder sheet fixes MOVE16 (AMMX) to an `(An)+`
source (`$0ED8`+An, extension `$5400`+EA-B) and lists MOVE8 (AMMX) as
`$0EC0`+nEA, extension `$4400`+EA-B (8 bytes).

Addressing modes MOVE16 (AMMX) supports (G, 2026-12-06):

| Mode | Supported (G) |
|---|---|
| source Vn (V0-V31) | yes |
| source `(An)`, `(An)+`, `-(An)`, `d16(An)`, `$abs.l` | yes |
| destination Vn (V0-V31) | yes |
| destination `(An)`, `(An)+`, `-(An)` | yes |
| destination `d16(An)` | **no** |

The register of the register forms is one of the 32 128-bit AMMX vector
registers V0-V31, not a data register (the 68080 has A0-A15, D0-D31,
FP0-FP31 and V0-V31), and `d16(An)` is not a supported destination of
MOVE16 or MOVE8 (AMMX) (G, 2026-12-11).

### MOVE2 condition codes (G, 2026-12-05)

MOVE2 is meant to set the same flags as two MOVEs in address order; a write
to an address register sets none.

### Acknowledged faults (G, 2026-12-05)

| # | Form | Fault | Intended (G) |
|---|---|---|---|
| 1 | CLR8/CLR16 `d16(An)` | Core 12889 cleared at An+$081E | clears at An+d16 |
| 2 | MOVE2 condition codes | not always the flags of two MOVEs | the same flags as two MOVEs |

Both are to be fixed in a future core. Whether a core has the fix is a
measurement: do it on the current core.

## Differences from AmigaOS / AROS / 68060

- None of these forms exist on the 68000-68060. On an older 68080 core the
  `$0E00` area decodes as MOVES (privileged) or as other forms.
- CLR.L sets Z and clears N, V and C; CLR8 and CLR16 leave the CCR
  unchanged (PRM). Replacing two CLR.L by one CLR8 is only exact where the
  flags are not read afterwards.
- The 68040/060 MOVE16 has only `(Ax)+,(Ay)+` and absolute forms; the AMMX
  MOVE16 at `$0EC0` takes two effective addresses.

## Do / Don't

- DO use CLR8 and CLR16 for memory clears, as the coding guidelines say (G,
  guidelines for AI rule 6): CLR16 for the bulk, CLR8 for an 8-byte rest.
- DON'T use CLR8/CLR16 with `d16(An)` on Core 12889: they clear at
  `An + $081E` there (G).
- DO use MOVE16 (AMMX) only in the supported modes (G). DON'T use a
  `d16(An)` destination with MOVE16 or MOVE8 (AMMX).
- DON'T expect a data register in the register forms of MOVE16/MOVE8
  (AMMX): the register is one of V0-V31 (G).
- DO write these forms as words (`dc.w`) where vasm does not know them.
- DO check for the exact core number in `$DFF3EA` before using these forms.
