---
title: Use all 32 data, FPU and vector registers (BANK, new FPU encoding, 128-bit AMMX)
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12900+"
  os: [any]
tags: [68080, registers, bank, fpu, ammx, datastm, dataldm, fstorem, floadm, vstorem, vloadm, fmovem, gunnar]
related:
  - core/cpu-68080/coding-guidelines.md
  - core/cpu-68080/bank-prefix.md
  - core/cpu-68080/decoder-reading-rules.md
  - core/cpu-68080/design-master.md
  - core/cpu-68080/fpu-performance-model.md
  - core/best-practices/keep-work-variables-in-registers.md
  - core/pitfalls/bank-prefix-pitfalls.md
sources:
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods of 2026-12-26 (core/cpu-68080/decoder/index.md)"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods for Core 12900, retrieved 2026-12-19 (replaced; see the git history of core/cpu-68080/decoder/)"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (BANK)"
---

## Goal

Speed: the 68080 is designed for 3 ALUs that read 6 and write 3 registers
per cycle. With 8 data registers that power can't be used; with 32 it can
(G, 2026-12-26).

## Technique

Gunnar's text is in
[coding-guidelines.md](../cpu-68080/coding-guidelines.md), under "Additions
relayed by WDrijver". This page puts it in working order.

### Which registers for what (G, 2026-12-26)

| Registers | Use them for | Instructions | BANK |
|---|---|---|---|
| A0-A7 | pointers | EA unit | no |
| D0-D31 | control flow, counting, integer work | integer | only for old instructions, see below |
| FP0-FP31 | floating point | the new FPU encoding only, never the old FPU instructions | never |
| V0-V31 (128-bit) | heavy data moving and processing | 128-bit AMMX | never |

The Design Master names 16 address registers; integer code has 8 "today"
(G, 2026-12-26).

### When an integer instruction needs BANK

- **D0-D7 only:** never. Put the most used variables there: it keeps the
  code shortest.
- **D8-D31, instruction has its own AA, BB or CC fields** in the
  [decoder map](../cpu-68080/decoder/index.md): no BANK. These are MOVS,
  MOVZ, MOVE2, MOVEH, MOVEX, MUL.L and DIV.L, for example. The sheet of
  2026-12-26 says BANK is "not allowed" on them.
- **D8-D31, any other (old) integer instruction:** put BANK in front of it.

BANK costs no speed, only size: one 16-bit word per instruction. That word
counts towards the size limits for pairing
([superscalar-issue.md](../cpu-68080/superscalar-issue.md)).

BANK can also make a third operand. Don't use that yet: it is not fully
tested in this release (G, 2026-12-26).

### Saving and restoring registers

One instruction per register file (G, 2026-12-26):

| Registers | Save | Restore | Never |
|---|---|---|---|
| D0-D31 | DATASTM | DATALDM | |
| FP0-FP31 | FstoreM | FloadM | FMOVEM |
| V0-V31 | VSTOREM | VLOADM | |

### Instructions that cross from data to vector registers

Counts, masks and constants stay in data registers; these instructions take
them from there (G, 2026-12-26):

| Instruction | Takes from Dn |
|---|---|
| SPLATB, SPLATW, SPLATL | the byte, word or long to fill a vector with |
| STOREBitMask ("storewithbitmask") | the bit mask |
| VMOVE16Count | the count |

### Check the core first

The guideline describes the newest cores. Core 12900 does not have all of it.
The [decoder map](../cpu-68080/decoder/index.md) shows the sheet of
2026-12-26, labelled Core 12969, not Core 12900:

| Instructions | Sheet for Core 12900 (2026-12-19) | Sheet of 2026-12-26 |
|---|---|---|
| Fload, Fstore, FloadM, FstoreM | planned | available |
| VLOADM, VSTOREM | not listed | available |
| DATASTM, DATALDM | not listed | listed (`$FExx`, low byte `$00` and `$02`) |

- On Core 12900, FstoreM and FloadM can't replace FMOVEM yet. Say so in the
  code when you have to use FMOVEM there.
- The sheet of 2026-12-26 does not say whether DATASTM and DATALDM count
  registers the way VSTOREM and VLOADM do (Count + 1). Test it on the target
  core before you rely on it.
- Before you encode any of these by hand, read
  [decoder-reading-rules.md](../cpu-68080/decoder-reading-rules.md).

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Register use, BANK rules, save and restore instructions, no FMOVEM, BANK costs no speed | (G) | newest cores | Addition to the coding guidelines, 2026-12-26 |
| BANK works with "ANY integer instruction" and is "not allowed" on instructions that reach 32 registers by themselves | (G) | newest cores | Note in the decoder sheet of 2026-12-26 |
| Fload, Fstore, FloadM and FstoreM are planned | (G) | 12900 | Decoder sheet retrieved 2026-12-19 (git history) |
| BANK is a prefix word for legacy instructions | (official) | any | PRM, [bank.md](../cpu-68080/prm/integer/bank.md) |

## When not to use

- Code that must also run on a core without these instructions, or on a
  68000-68060.
- Address modes: the PRM marks banked address modes as not implemented, so
  don't use D8-D31 as an index register.
