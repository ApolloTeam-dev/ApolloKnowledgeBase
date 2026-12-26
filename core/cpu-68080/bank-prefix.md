---
title: 68080 BANK prefix and register naming
type: reference
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, bank, e-registers, b-registers, encoding]
related:
  - core/cpu-68080/prm/integer/bank.md
  - core/cpu-68080/prm/b-registers.md
  - core/pitfalls/bank-prefix-pitfalls.md
  - core/best-practices/use-all-32-registers.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 7.1"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "lessons/2026-12-fpu-bank-core-12969.md"
---

## Summary

The BANK prefix (`$71xx`) gives legacy instructions access to E0–E23. On a
single-register operand both bank fields must be set.

## Details

### Register naming

- Team naming (G): D0–D31 and A0–A15, where E0–E7 = D8–D15, E8–E15 =
  D16–D23, E16–E23 = D24–D31, and B0–B7 = A8–A15.
- vasm still wants `e0`–`e23` and `b0`–`b7`.

### Encoding

- BANK prefix `$71xx`, layout `0111 ccc1 SSCC AABB`.
- AA banks the register **source**, BB the register **destination**:
  `01` = E0–E7, `10` = E8–E15, `11` = E16–E23.
- `$71xx` with SS ≠ 0 is illegal.

### When BANK is needed (G, 2026-12-26)

- Old integer instructions need BANK to reach D8–D31. BANK allows any of
  them to use all 32 data registers.
- Instructions with their own AA, BB or CC fields (MOVS, MOVZ, MOVE2, MOVEH,
  MOVEX, MUL.L, DIV.L) reach D0–D31 without it. Don't put BANK on them.
- AMMX and FPU instructions never take BANK.
- BANK costs no speed, only code size: keep the most used variables in
  D0–D7.
- The third operand that BANK can give is not fully tested yet: don't use it.

Older cores had gaps, see
[bank-prefix-pitfalls.md](../pitfalls/bank-prefix-pitfalls.md). The whole
coding style is in
[use-all-32-registers.md](../best-practices/use-all-32-registers.md).

### Single register operand

For instructions with one register operand (tst, clr, neg, not, ext, swap,
scc, bitfields, the dbcc counter) and for `#imm,Rn`: **AA must equal BB**,
for example `$7105`, `$710A`, `$710F` (official).

- AA alone: the plain Dn is used.

### B registers

- Supported forms: `movea.l <ea>,Bn`, `move.l Bn,<ea>` (ea not An/Bn),
  `lea <ea>,Bn`, `lea (Bn),An`, `addq/subq #,Bn` (CCR unchanged) and
  `cmp.l Bn,Dn`. B registers are fully usable as AMMX address registers.
- `add.l Bn,Dn` and `move.l An,Bn` are not supported.

### Task switches

E and B registers survive task switches only with the Apollo bit set (SR
bit 11, per program) or under ApolloOS. See
[prm/apollo-bit.md](prm/apollo-bit.md).

### FPU

**Never put BANK on an FPU instruction** (G, 2026-12-26; first announced for
future cores on 2026-10-26). Use the new FPU encoding instead: it reaches
FP0-FP31 and has three operands without BANK. The decoder sheet for Core
12969 marks it as available, see [decoder/3dnow.md](decoder/3dnow.md).

Test runs on Core 12969 agree: the core ignores BANK in front of an FPU
instruction, without an exception, and the result is wrong. The new encoding
gave right results in the same test. See
[bank-prefix-pitfalls.md](../pitfalls/bank-prefix-pitfalls.md) and
[the lesson](../../lessons/2026-12-fpu-bank-core-12969.md).

## Differences from AmigaOS / AROS / 68060

- The 68000–68060 have no BANK prefix, no E and no B registers.
- The PRM's BANK page says AA = BB for single operands; vasm 2.0f/2.0g does
  not follow that. See [bank-prefix-pitfalls.md](../pitfalls/bank-prefix-pitfalls.md).

## Do / Don't

- DO set AA = BB for single-register operands and `#imm,Rn`.
- DON'T put a BANK prefix on FPU or AMMX instructions in new code, or on an
  instruction that has its own AA, BB or CC fields.
