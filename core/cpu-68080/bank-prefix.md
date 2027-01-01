---
title: "BANK prefix: D8-D31 in the old integer instructions"
type: reference
owner: TuKo1982
status: draft
origin: ai-assisted
basis: [core-developer, measured, official]
measured_on: "Core 13083"
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, bank, d8-d31, a8-a15, encoding, vasm, fpu]
related:
  - core/cpu-68080/prm/integer/bank.md
  - core/cpu-68080/prm/programming-model.md
  - core/best-practices/use-all-32-registers.md
  - core/cpu-68080/decoder-reading-rules.md
sources:
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods (core/cpu-68080/decoder/index.md)"
  - "Gunnar (core developer), D8-D31 and A8-A15: names and use, 2026-12-18 (relayed by WDrijver)"
  - "Summary of the core development status, relayed by WDrijver, 2026-12-31"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (BANK)"
  - "Cycle and result tests on a V4 UniCorn, core 13083, cycle counter CCC, 2026-12-31"
---

## Summary

BANK is a 16-bit word in front of an old integer instruction that gives it access
to D8-D31. It costs 2 bytes and no time. Newer integer instructions, AMMX and the
FPU never take it (G).

## Details

### Why it exists

- A register field in an old instruction has 3 bits: 8 registers. D0-D31 need 5
  bits. BANK adds the 2 missing bits for each operand (2026-12-31).
- It works on the next instruction only. Each old instruction that uses D8-D31
  needs its own BANK (2026-12-31).

### When you need it (G, 2026-12-26)

| Instruction | D8-D31 |
|---|---|
| Any old integer instruction | with BANK |
| Instruction with its own `AA`, `BB`, `CC` or `LL` fields in the [decoder sheet](decoder/index.md): MOVS, MOVZ, MOVE2, MOVEH, MOVEX, MUL.L, DIV.L and others | without BANK; BANK is not allowed |
| AMMX and FPU | never BANK |

- D0-D7 need no BANK. Put the most used variables there: the code stays shortest.
- BANK can also give a third operand (2026-12-31): see "Third operand" below.
- D8-D31 are not index registers (G, 2026-12-18).
- **D8-D31 don't work as the source of MOVEA, ADDA or SUBA** (measured with AA
  alone, BB alone and AA = BB, 2026-12-31): MOVEA takes D0-D7, and ADDA and SUBA can write to
  another address register. Copy the value to D0-D7 first. CMPA works, with BB = 0.
- Tested (M): 3174 forms of the old integer instructions with BANK, with two operands
  and most address modes. Result, memory and condition codes are the same as without
  BANK, and D0-D7 with the same number stay as they are. Third operands and
  D8-D31 as a source for an address register were not in this test.

### Encoding

`0111 ccc1 00CC AABB`: AA extends the source register, BB the destination.

| AA or BB | Registers |
|---|---|
| 00 | D0-D7 |
| 01 | D8-D15 |
| 10 | D16-D23 |
| 11 | D24-D31 |

- With an address register as source, AA stays 0: `move.l a0,d11` is
  `$7101,$2608`. With AA set, `$7104` or `$7105`, the result is wrong (measured,
  2026-12-31).
- `CC` and `ccc` belong to the third operand: 0 when there is none.
- With one register operand (`tst`, `clr`, `neg`, `not`, `ext`, `swap`, `scc`, the
  counter of `dbra`) and with `#imm,Dn`, set AA and BB to the same value
  (official).

```asm
    dc.w    $7105           ; BANK, AA = BB = 01
    tst.l   d1              ; tests D9
    dc.w    $7105
    add.l   #100000,d2      ; D10 = D10 + 100000
```

### Third operand

`CCccc` is the number of the destination register, XORed with the number of the
second operand `BBbbb` (official). With 0 the result goes to the second operand,
as in a plain old instruction.

```asm
    dc.w    $7300           ; BANK, CCccc = 2 XOR 3 = 1
    add.l   d1,d2           ; D3 = D2 + D1, D2 stays
```

### Names in the assembler

vasm still uses older names: `e0`-`e23` for D8-D31 and `b0`-`b7` for A8-A15.
In the instructions of the decoder sheet it also takes `d8`-`d31` and `a8`-`a15`.
Its BANK words for single operands and `#imm,Dn` can be wrong: see
[vasm-68080-encoding-issues.md](../../toolchain/pitfalls/vasm-68080-encoding-issues.md).

### A8-A15

BANK does not reach them. The instructions that do are in
[programming-model.md](prm/programming-model.md).

### BANK in front of an FPU instruction

The FPU takes no BANK. ApolloCrossDev's vasm gives an error for it from 2027-01-01 on;
older ones wrote it without a warning. Use the new FPU encoding
([fpu-format.md](prm/fpu/fpu-format.md)).

To find it in an existing program, look for a `$7xxx` word directly in front of an
`$F2xx` word.

## Differences from AmigaOS / AROS / 68060

- The 68000-68060 have no BANK and only D0-D7.

## Do / Don't

- DO set AA = BB for a single register operand.
- DO check hand-written BANK words with a disassembler that knows the 68080.
- DON'T put BANK on AMMX, FPU, or an instruction with its own register fields.
