---
title: BANK prefix traps (single operands, unsupported instructions, FPU)
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080, toolchain]
applies_to:
  core: "Core 12830+"
  os: [any]
tags: [68080, bank, e-registers, b-registers, vasm, encoding, fpu]
related:
  - core/cpu-68080/bank-prefix.md
  - core/cpu-68080/prm/integer/bank.md
  - core/cpu-68080/prm/b-registers.md
  - core/cpu-68080/decoder/3dnow.md
  - core/best-practices/use-all-32-registers.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rule 23), 7.1 and 9.4"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "lessons/2026-12-fpu-bank-core-12969.md"
---

## Symptom

Code with E registers silently uses a plain D register instead, or gives a
wrong result.

**FPU code with BANK on Core 12969 gives wrong numbers, without an
exception.**

## Cause

- For a single-register operand (tst, clr, neg, not, ext, swap, scc,
  bitfields, the dbcc counter) and for `#imm,Rn`, both bank fields must be
  set: AA = BB (official).
- Banking does not work yet for add, sub, and, or, cmp, addx, subx, mul,
  div, abcd, sbcd, pack, unpk, exg, bfextu, bfexts, bfins (official list).
  This is the state of the older cores in `applies_to`. For the newest cores
  Gunnar says that BANK allows any integer instruction to use all 32 data
  registers (G, 2026-12-26), which ranks above this list. Test the form you
  need on the target core.
- **FPU instructions never take BANK** (G, 2026-12-26). Test runs on Core
  12969 show what happens when they have it ([lesson](../../lessons/2026-12-fpu-bank-core-12969.md)): the core
  runs the instruction as if the prefix were not there.
  - E0-E23 become FP0-FP7: E0, E8 and E16 are all FP0.
  - The third operand is lost: `fadd fp0,fp1,fp2` writes FP1, not FP2.

## Wrong

```asm
    add.l   e6,d1           ; banking not supported for add
    cmp.l   e2,d0           ; banking not supported for cmp
    fmove.s (a0)+,e0        ; BANK on FPU: loads FP0 on Core 12969
    fadd    fp0,fp1,fp2     ; BANK on FPU: writes FP1 on Core 12969
```

## Right

- Hand-encode single-operand and `#imm,Rn` BANK forms with AA = BB, for
  example `$7105`, `$710A`, `$710F` as the prefix word, and `$7105`, `$D2BC`
  for `add.l #imm,En`.
- Do arithmetic and compares in a plain Dn: move the E register into a Dn,
  operate, move it back.
- For FPU code, use the new FPU encoding: FP0-FP31 and three operands, no
  BANK ([decoder/3dnow.md](../cpu-68080/decoder/3dnow.md)). For example,
  Fload.s (a0)+,FP8 is `$FC18 $8021`, and FADD FP0,FP1,FP2 is
  `$FC00 $12E8`. On a core without it, use FP0-FP7 and two operands.

## Detection

Decode every hand-encoded `dc.w` with an 080-aware disassembler and check its
length. Check vasm listings (`-L`) for BANK words on single-operand and
`#imm` instructions.

For FPU code, look for a BANK word (`$71xx`, or `$7xxx` with a third operand)
directly in front of an `$F2xx` word. vasm writes it without a warning for E
registers and for three-operand FPU instructions. An FPU command word or an
offset can look the same, so decode the instruction before it too.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| AA = BB for single operands; list of instructions where banking is not handled correctly | (official) PRM, BANK and integer-unit pages | any | Manual |
| BANK allows any integer instruction to use 32 data registers | (G) | newest cores | Addition to the coding guidelines, 2026-12-26 |
| No BANK on FPU instructions; always use the new FPU encoding | (G) | newest cores | Addition to the coding guidelines, 2026-12-26 |
| BANK on FPU instructions is ignored, no exception, wrong results; the new encoding is right | test runs, 2026-12-26 | Core 12969 | [Lesson](../../lessons/2026-12-fpu-bank-core-12969.md): single instructions, and the matrix routines of maggie.library |
