---
title: "Reading Gunnar's decoder sheet for the 128-bit 68080 redesign cores"
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12942-12952"
  os: [any]
tags: [68080, decoder, ammx, 128-bit, vloadm, vstorem, fload, redesign]
related:
  - core/cpu-68080/decoder/index.md
  - core/cpu-68080/decoder/ammx.md
  - core/cpu-68080/decoder/3dnow.md
  - core/cpu-68080/prm/ammx/pmula.md
  - core/cpu-68080/coding-guidelines.md
sources:
  - "Gunnar (core developer), decoder sheet decoder_cpu-5.ods, 2026-12-25 (relayed by WDrijver)"
  - "Gunnar (core developer), answers on the 128-bit flag, register numbering and MOVE16 Vn, 2026-12-18 (relayed by WDrijver)"
  - "Gunnar (core developer), colour legend of the sheet, 2026-12-20 (relayed by WDrijver)"
  - "Gunnar (core developer), answers on VLOADM/VSTOREM, LSR.Q/LSL.Q, Fload and the 5th register bit, 2026-12-25 (relayed by WDrijver)"
  - "WDrijver, decisions on the sheet's PACKPIX/UNPACKPIX order and on PADDss/PSUBss, 2026-12-25"
  - "Ammx128Probe test tool (ApolloOS-R10-Dev branch 68080-Redesign-2027, tools/tests/amiga/Ammx128Probe.c), runs on V4 with cores 12942 and 12952, 2026-12-25"
---

## Project

ApolloOS-R10-Dev, branch `68080-Redesign-2027` (2026-12-18 to 2026-12-25):
a test ROM for the alpha cores of the new 68080 design (no 64-bit AMMX, no
LOAD/STORE, 128-bit AMMX on V0-V31, FP0-FP31). Each alpha core was checked
with the test tool Ammx128Probe against Gunnar's decoder sheet, the leading
source for encodings. This lesson lists everything that was needed **besides
the sheet** to read it correctly, and which entries in the sheet were wrong or
missing. Sheet version: `decoder_cpu-5.ods` (2026-12-25). Last core probed:
12952 (its core register reads 12953).

## What went well

- After the rules below were applied, probe 54ea6347 on core 12952 matched
  the sheet on every instruction that has an agreed model. The only
  exceptions were PADDss.W and PSUBss.W, which are on hold.
- Asking Gunnar short, concrete questions (one encoding, one expected
  result) got answers within minutes.
- The probe prints the raw words and results, so a wrong "expected" value
  could be told apart from a core fault afterwards.

## What went wrong

### Facts the sheet does not give (needed to read it)

1. **The 128-bit flag is word 2 bit 6 = 1** (G, 2026-12-18). The sheet's
   bit-6 column shows `0` on every AMMX row, the 128-bit forms included. Read
   literally, that gives the 64-bit form. Example: VSTOREM V0-V31 is
   `FE58 0F45`, not `FE58 0F05`.
2. **The 5th register bit goes by field position, not by field name**
   (G, 2026-12-25). A register field in word 2 bits 15-12 takes its bit 4
   from word 1 bit 7. A field in bits 11-8 takes it from word 1 bit 6. The
   sheet's labels (B, D, StartReg, Count, FP register) do not show this.
   Example: Fload.d (a0)+,FP16 is `FC98 0041`, not `FC58 0041`.
3. **Register number = 5th bit × 16 + 4-bit field**, for V0-V31 and
   FP0-FP31 (G, 2026-12-18, "as before").
4. **VLOADM/VSTOREM** (G, 2026-12-25): Count is the number of repeats, so
   the instruction moves Count+1 registers (1 to 32). Each register is
   128 bits (16 bytes), stored in order from StartReg, and (a0)+ moves by
   16 × (Count+1). The B bit is StartReg bit 4 and the D bit is Count bit 4.
   - V0-V31: VSTOREM `FE58 0F45`, VLOADM `FE58 0F43`.
   - With bit 6 = 0, VSTOREM writes 8 zero bytes and VLOADM loads nothing,
     whatever Count is. This is taken as intended until Gunnar confirms it
     (WDrijver, 2026-12-25).
5. **LSR.Q/LSL.Q** (G, 2026-12-25): they shift each 64-bit half by 1 bit,
   with `#1` written in word 2 bits 15-12. Sheet 5 shows the fixed `0001`;
   earlier sheets did not.
6. **The sheet has no semantics column.** What an instruction computes comes
   from the PRM or from Gunnar:
   - MULA ($19) = PMULA ([../core/cpu-68080/prm/ammx/pmula.md](../core/cpu-68080/prm/ammx/pmula.md)),
     per pixel: d = a + (alpha × b) >> 8, unsigned saturated, with alpha
     from the top byte of (ea) and the alpha byte of d = 0.
   - C2P: the PRM rule carried over to 16 bytes, one word per plane.
7. **The PRM's 64-bit examples do not carry over to 128-bit cross-lane
   instructions** (C2P, PACKPIX, UNPACKPIX). The core's order is the
   definition (WDrijver, 2026-12-25: "Consider the sheet to be correct"):
   - PACKPIX 128 (`B.D(EA)`, written to memory) gives D-high, B-high,
     D-low, B-low;
   - UNPACKPIX gives the 8-byte groups in the order 1, 3, 2, 4.
8. **The colour legend is not in the sheet** (G, 2026-12-20):
   - dark green = available; light green = available with drawbacks;
   - dark red and bright red (#ff0000) = never use;
   - rose = 64-bit AMMX, don't use, to be removed;
   - grey = planned; blue = new 128-bit AMMX, use it, needs more testing;
   - bright green on the FPU tab = dark green;
   - orange MAC rows are not relevant.
9. **NEWFPU (former 3DNOW) tab legend.** It is in the sheet itself, not in
   the AKB pages:
   - R=1 FF=11: reg,reg,reg;
   - R=0: FF=00 signed long, 01 single, 10 double (memory only);
   - R=1 FF=00: store signed long, round to zero;
   - R=1 FF=11: store unsigned long, round to zero.
   - Fload/Fstore reach all 32 FP registers (G, 2026-12-25).
   - FP8 and D8 (E0) are separate registers.
10. **Things outside the sheet that the redesign ROM needs:**
    - MOVE16 Vn,(a0)+ = `$0EC0+(n&7), $5418|((n>>3)<<8)`;
      MOVE16 (a0)+,Vn = `$0ED8, $5400|((n>>3)<<6)|(n&7)` (G, 2026-12-18);
    - ACC0/ACC1 through MOVEC $81C/$81D: a read clears them, so a save must
      write the value back.
11. **A core without 64-bit AMMX cannot boot a ROM or disk that uses it.**
    The R9.9.x ROMs save D0-D7 with 64-bit STORE/LOAD in the interrupt code.
    On core 12942 a soft-kicked R9.9.13-beta crashed, while a vanilla R9.55
    card booted. The probe was therefore run from the R9.55 card.
12. **The core register can read a different number than the file name**:
    12942 reads 12948, and 12952 reads 12953.

### Wrong in the sheet (versions 4 and 5 of 2026-12-25)

| Entry | Sheet says | Correct (source) | Status |
|---|---|---|---|
| Bit 6 of every AMMX row | `0` | `1` for the 128-bit form (G, 2026-12-18) | still in sheet 5 |
| PADDss.W ($15) / PSUBss.W ($17) | signed saturation | core 12942/12952 saturates unsigned (as the PRM "us") | on hold, retest in a later core (WDrijver) |
| VLOADM / VSTOREM | sheet 4: identical bits | sheet 5: low byte 011 (VLOADM) / 101 (VSTOREM) | fixed in sheet 5 |
| SPLATL | sheet 4: same fixed bits as LOAD | corrected in sheet 5 | fixed in sheet 5 |
| LSR.Q / LSL.Q | before sheet 5: register field, no fixed value | `0001` in word 2 bits 15-12 (G) | fixed in sheet 5 |
| Register field names | name only (B, D, StartReg, Count) | 5th bit by position (rule 2) | not in sheet |

## What the AI got wrong

- **Read the bit-6 column literally.** The ROM and the probe used
  VSTOREM/VLOADM `$0F05/$0F03` (64-bit form). The result was reported to
  Gunnar as a core fault, until WDrijver asked whether the sheet had been
  misread.
- **Picked the 5th register bit by field name.** Fload/Fstore FP16-FP31
  were encoded with word 1 bit 6 (`FC58`) instead of bit 7 (`FC98`), and
  the result "FP16-31 read 0" was reported as a core fault.
- **Stretched the PRM's 64-bit examples to 128 bits** for PACKPIX,
  UNPACKPIX and C2P, and called the core's (correct) order wrong.
- **Used a wrong LSR.Q encoding** (register in bits 15-12 instead of `#1`).
- **Blamed the flash ROM** for the boot failure on core 12942. The cause
  was the soft-kicked R9.9 ROM with its 64-bit interrupt save.
- **Parsed the sheet's colours from the .ods XML**, which misses inherited
  cell styles. The rendered PDF showed other colours.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| 128-bit = word 2 bit 6 | (G) 2026-12-18 | 12901+ | Gunnar's answer; probe PAND `FE02 3448` right on 128 bits |
| 5th register bit by field position | (G) 2026-12-25 | 12952 | Gunnar's answer; probe Fload/Fstore FP16, FP31 with `FC98` OK |
| VSTOREM/VLOADM Count+1 × 16 bytes | (G) 2026-12-25 | 12952 | Ammx128Probe 54ea6347: Count 0, 1, 3, 15, 31 and start V4 Count 7, both instructions: 12 of 12 OK; a0 +512 for `FE58 0F45` |
| Bit 6 = 0: 8 zero bytes, nothing loaded | probe | 12952 | same run, 6 + 6 cases |
| LSR.Q/LSL.Q #1 per 64-bit half | (G) 2026-12-25 | 12952 | probe `FE02 1478` / `FE02 1479` OK |
| MULA = PMULA | (official) PRM | 12942, 12952 | probe model, 4 pixels |
| PACKPIX / UNPACKPIX order | WDrijver 2026-12-25 | 12942, 12952 | probe models in the core's order OK |
| PADDss.W / PSUBss.W unsigned | probe | 12942, 12952 | result equals the PRM "us" model |
| FP8 and D8 separate | probe | 12952 | E0 unchanged after Fload FP8 |

## Candidates for distillation

- Done in the same PR: [../core/cpu-68080/decoder-reading-rules.md](../core/cpu-68080/decoder-reading-rules.md) holds rules 1-10 and the error table, and every generated decoder page links to it. Still open for `core/cpu-68080/decoder/index.md` (via `tools/intake/cpudecoder.py`): a
  "Reading the sheet" section with rules 1-3 (bit 6 = 128-bit, 5th bit by
  position, register number), the 2026-12-20 colour legend (rule 8) and the
  NEWFPU legend (rule 9). The converter could also set bit 6 in the 128-bit
  rows.
- New PRM-style pages for VLOADM/VSTOREM and the NEWFPU Fload/Fstore, once
  the core is released (rules 4 and 9).
- `pitfalls/`: "a core without 64-bit AMMX does not boot an R9.9 ROM"
  (rule 11).
- `best-practices/`: when a probe disagrees with the sheet, check the
  encoding (bit 6, 5th bit) before reporting a core fault.
