---
title: "68080 integer unit"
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
tags: [68080, integer, bank, d8-d31]
related:
  - core/cpu-68080/bank-prefix.md
  - core/cpu-68080/prm/integer/bank.md
  - core/cpu-68080/prm/instruction-fusing.md
  - core/best-practices/use-all-32-registers.md
sources:
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods (core/cpu-68080/decoder/)"
---

## Summary

Every integer instruction can use all 32 data registers. New instructions do so
by themselves, old ones with the BANK prefix.

## Details

| Instructions | How they reach D8-D31 |
|---|---|
| MOVS, MOVZ, MOVE2, MOVEH, MOVEX, MULU.L, MULS.L, DIVU.L, DIVS.L, MAAC and its family | Their own `AA`, `BB`, `CC` or `LL` fields. BANK is not used on them |
| All other integer instructions | BANK in front ([integer/bank.md](integer/bank.md)) |

- The fields in the [decoder sheet](../decoder/index.md) show which kind an
  instruction is (G, 2026-12-26).
- BANK makes an instruction 2 bytes longer, not slower (G, 2026-12-26). So keep
  the most used variables in D0-D7.
- An instruction that BANK makes a 3-operand instruction: ignore this for now (G,
  2026-12-26). The core makes some 3-operand instructions itself, by fusing two
  instructions ([instruction-fusing.md](instruction-fusing.md)).
- The design is three ALUs that read 6 registers and write 3 in each cycle (G,
  2026-12-26). More registers in use means fewer waits.
- Which instructions can run in the 2nd and 3rd pipe is in the decoder sheet, per
  instruction.
- The condition codes (CCR) are set as on the 68000: not when an address register
  is the destination. AMMX instructions leave them alone, and the FPU has its own.
  The page of each new instruction says what it does.
- There is no 64-bit integer arithmetic. Use AMMX for wider data.

The instructions that the 68080 adds are listed in [index.md](index.md).

## Differences from AmigaOS / AROS / 68060

- The 68000-68060 have 8 data registers and no BANK.

## Do / Don't

- DO use the short forms ADDIW.L, CMPIW.L and MOVIW.L for small constants.
- DON'T put BANK on an instruction that has its own register fields, or on AMMX
  and FPU instructions (G).
