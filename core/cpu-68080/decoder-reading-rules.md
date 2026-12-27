---
title: "How to read Gunnar's decoder sheet (rules the sheet does not show)"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured, official]
measured_on: "Core 12991"
components: [cpu-68080]
applies_to:
  core: "Core 12901+"
  os: [any]
tags: [68080, decoder, ammx, 128-bit, encoding, vloadm, vstorem, fload, newfpu]
related:
  - core/cpu-68080/decoder/index.md
  - core/cpu-68080/decoder/ammx.md
  - core/cpu-68080/decoder/3dnow.md
  - core/cpu-68080/prm/ammx/ammx-format.md
  - core/pitfalls/bank-prefix-pitfalls.md
sources:
  - "Gunnar (core developer), decoder sheet decoder_cpu.ods, 2026-12-26 (core/cpu-68080/decoder/ammx.md)"
  - "WDrijver, decision to label the sheet of 2026-12-26 Core 12969, 2026-12-26"
  - "Gunnar (core developer), answers on the 128-bit flag, register numbering and MOVE16 Vn, 2026-12-18 (relayed by WDrijver)"
  - "Gunnar (core developer), colour legend of the decoder sheet, 2026-12-20 (relayed by WDrijver)"
  - "Gunnar (core developer), answers on VLOADM/VSTOREM, LSR.Q/LSL.Q, Fload and the 5th register bit, 2026-12-25 (relayed by WDrijver)"
  - "Gunnar (core developer), decoder sheet decoder_cpu-5.ods, 2026-12-25 (relayed by WDrijver)"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Project lesson 2026-12-68080-redesign-decoder-sheet"
  - "Project lesson 2026-12-fpu-bank-core-12969"
  - "WDrijver, rule on naming the lower-ranked source of a question, 2026-12-26"
---

## Summary

Gunnar's decoder sheet (`sources/official/cpu-decoder/decoder_cpu.ods`,
generated into [decoder/](decoder/index.md)) leads for encodings. It does not
show everything needed to read it, though. Some of its columns, read
literally, give the wrong instruction. This page lists the rules from the
core developer (G) that go with the sheet, and the sheet entries known to be
wrong. Read it before you encode or test anything from the sheet, and check
it again with every new sheet release.

## Details

### Encoding rules the sheet does not show

1. **128-bit AMMX = word 2 bit 6 = 1** (G, 2026-12-18). The sheet's bit-6
   column shows `0` on every AMMX row, the 128-bit forms included. Set the
   bit yourself:
   - VAND v2,v3,v4 = `FE02 3448`;
   - VSTOREM V0-V31 = `FE58 0F45` (`FE58 0F05` is the 64-bit form).
2. **The 5th register bit goes by field position, not by field name**
   (G, 2026-12-25):
   - a register field in word 2 bits 15-12 takes its bit 4 from word 1
     bit 7;
   - a field in word 2 bits 11-8 takes it from word 1 bit 6.

   This holds whatever the sheet calls the field: B, D, StartReg, Count or
   the FP register of Fload/Fstore. Example: Fload.d (a0)+,FP16 =
   `FC98 0041` (not `FC58`).
3. **Register number = 5th bit × 16 + 4-bit field**, for V0-V31 and
   FP0-FP31 (G, 2026-12-18).
4. **AA, BB, CC show which instructions don't need BANK** (G, 2026-12-26).
   They are the extra register bits of the operands. An integer instruction
   that has them reaches D0-D31 by itself, and BANK is not used on it. An
   integer instruction without them needs BANK for D8-D31. AMMX and FPU
   instructions never take BANK. Assemblers and debuggers can use this rule.

### Semantics the sheet does not give

The sheet has encodings and colours only. What the AMMX instructions do is in
[prm/ammx/ammx-format.md](prm/ammx/ammx-format.md) and the pages it lists,
from Gunnar's answers and a hardware test of every instruction. For the other
units, semantics come from Gunnar, then from the PRM
([prm/index.md](prm/index.md)).

- **NEWFPU tab** (called 3DNOW before sheet 5), from the legend in the sheet
  itself:
  - R=1 FF=11: reg,reg,reg;
  - R=0: FF=00 signed long, 01 single, 10 double (memory only);
  - R=1 FF=00: store signed long, round to zero;
  - R=1 FF=11: store unsigned long, round to zero.
  - On Core 12991 the two store forms with R=1 give wrong, changing results
    (M). Use FINTRZ and Fstore.L ([prm/fpu/fload.md](prm/fpu/fload.md)).
  - A data register operand is D0-D7 only (M, Core 12991), see
    [prm/fpu/fpu-format.md](prm/fpu/fpu-format.md).
  - Fload/Fstore reach all 32 FP registers (G, 2026-12-25). FP8-FP31 are
    not D8-D31 (E0-E23): separate register files.
  - In reg,reg,reg, the first register is in the EA field, with its bit 4 in
    word 1 bit 8 (A). FSUB gives FD = FB - first register.
  - Examples that gave right results in test runs:

    | Instruction | Words |
    |---|---|
    | Fload.s (a0)+,FP8 | `FC18 8021` |
    | Fload.s (a0)+,FP16 | `FC98 0021` |
    | Fstore.s FP24,(a1)+ | `FC99 8022` |
    | FADD FP0,FP1,FP2 | `FC00 12E8` |
    | FSUB FP0,FP1,FP2 | `FC00 12E9` |
    | FMUL FP8,FP16,FP24 | `FCC8 08EB` |

- **Not in the sheet, needed for a context switch** (G, 2026-12-18):
  - MOVE16 Vn,(a0)+ = `$0EC0+(n&7), $5418|((n>>3)<<8)`;
  - MOVE16 (a0)+,Vn = `$0ED8, $5400|((n>>3)<<6)|(n&7)`;
  - ACC0/ACC1 are read through MOVEC $81C/$81D. A read clears them, so a
    save writes the value back.

### Colour legend (G, 2026-12-20)

This replaces the 2026-12-02 and 2026-12-17 legends in
[decoder/index.md](decoder/index.md) for sheets from Core 12901 on.

| Colour | Meaning |
|---|---|
| dark green | available |
| bright green (#00a933, FPU tab) | same as dark green (WDrijver, 2026-12-20) |
| light green | available, with drawbacks |
| blue (AMMX column 1) | new 128-bit AMMX: use it, needs more testing |
| rose | 64-bit AMMX: don't use, will be removed |
| dark red, bright red (#ff0000) | never use |
| grey | planned, not implemented |
| orange (MAC rows) | not relevant (WDrijver, 2026-12-20) |

Check colours on a rendered copy (PDF) of the sheet. A parse of the .ods
style XML misses inherited cell styles.

### Known errors in the sheet

| Entry | Sheet says | Correct | Status |
|---|---|---|---|
| Bit 6 on every AMMX row | `0` | `1` for the 128-bit form (G, 2026-12-18) | still in sheet 5 (2026-12-25) |
| Register field names | name only | 5th bit by position (rule 2) (G, 2026-12-25) | not in the sheet |

### Core numbers

- The core register ($DFF3EA) can report a different number than the
  core's file name: UNICORN_12942 reads 12948, and UNICORN_12952 reads
  12953.
- Each sheet release belongs to one core release. Name both when you
  report results.
- The sheet of 2026-12-26 names no core. It belongs to Core 12969, the
  current development core since 2026-12-26 (WDrijver). It is not the
  sheet for Core 12900.
- The sheet of 2026-12-27 names no core either. It is labelled with the
  current core. Every AMMX instruction in it was tested on that core and works
  as the sheet encodes it.

## Differences from AmigaOS / AROS / 68060

- The 68000-68060 have no V, B, E or FP8-FP31 registers. Their encodings
  carry no 5th register bit and no 128-bit flag.
- On the redesign cores (no 64-bit AMMX), code that uses LOAD/STORE or other
  64-bit AMMX fails. The R9.9.x ROMs save D0-D7 with 64-bit STORE/LOAD in
  their interrupt code and do not boot there.

## Do / Don't

- DO set word 2 bit 6 yourself for every 128-bit AMMX form.
- DO take the 5th register bit from the field's position (bits 15-12 → word 1
  bit 7, bits 11-8 → word 1 bit 6).
- DO check a disagreement between a test result and the sheet against these
  rules (bit 6, 5th bit) before you report a core fault.
- DO add each new answer from Gunnar about reading the sheet to this page.
- DO treat the decoder sheet and the coding guidelines (`coding.txt` with its
  additions) as leading. When a question comes up because a lower-ranked
  source (the PRM, AROS or ApolloOS code, the Motorola manuals, GCC) says
  something else or adds something the sheet doesn't have, name that source
  in the question or feedback, so the reader sees where the question comes
  from (WDrijver, 2026-12-26). Example: FPCR/FPSR/FPIAR come from AROS's
  task switch and Motorola, not from the sheet.
- DON'T read the sheet's bit-6 column literally.
- DON'T take an AMMX example from the PRM: it describes the removed 64-bit
  unit.
