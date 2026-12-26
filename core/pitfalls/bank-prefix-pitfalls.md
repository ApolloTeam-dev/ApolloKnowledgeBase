---
title: BANK prefix traps (single operands, unsupported instructions)
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080, toolchain]
applies_to:
  core: "Core 12830-12841"
  os: [any]
tags: [68080, bank, e-registers, b-registers, vasm, encoding]
related:
  - core/cpu-68080/bank-prefix.md
  - core/cpu-68080/prm/integer/bank.md
  - core/cpu-68080/prm/b-registers.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rule 23), 7.1 and 9.4"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
---

## Symptom

Code with E registers silently uses a plain D register instead, or gives a
wrong result.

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

## Wrong

```asm
    add.l   e6,d1           ; banking not supported for add
    cmp.l   e2,d0           ; banking not supported for cmp
```

## Right

- Hand-encode single-operand and `#imm,Rn` BANK forms with AA = BB, for
  example `$7105`, `$710A`, `$710F` as the prefix word, and `$7105`, `$D2BC`
  for `add.l #imm,En`.
- Do arithmetic and compares in a plain Dn: move the E register into a Dn,
  operate, move it back.

## Detection

Decode every hand-encoded `dc.w` with an 080-aware disassembler and check its
length. Check vasm listings (`-L`) for BANK words on single-operand and
`#imm` instructions.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| AA = BB for single operands; list of instructions where banking is not handled correctly | (official) PRM, BANK and integer-unit pages | any | Manual |
| BANK allows any integer instruction to use 32 data registers | (G) | newest cores | Addition to the coding guidelines, 2026-12-26 |
