---
title: vasm 68080 encodings that are wrong or missing
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, source-code]
components: [toolchain, cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [vasm, fpu, bank, ammx, encoding, branches, listing]
related:
  - core/cpu-68080/bank-prefix.md
  - toolchain/vasm-assembler.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 9.4"
  - "ApolloCrossDev Compilers/_archives/vasm/vasm.tar.tar: vasm 2.0f"
---

## Symptom

Assembled 68080 code does something else than the source says, or the
binary differs from what another assembler (Devpac, ASM1) produces, without
any error or warning from vasm.

## Cause

vasm 2.0f/2.0g (ApolloCrossDev ships 2.0f) handles these 68080 cases
differently from the core:

vasm calls D8-D31 `e0`-`e23` and A8-A15 `b0`-`b7`.

| Source | What vasm does | Effect |
|---|---|---|
| BANK single operand (`tst e6`, `clr e2`) | Sets AA only | Uses the plain Dn: `tst e6` tests d6 |
| `add.l #imm,En` | Sets BB only (`$7101`) | Writes plain Dn + imm into En |
| `add.l b1,d0` | Emits `$71F1`, a BANK word with SS ≠ 0 | Illegal instruction. Don't use A8-A15 yet (G, 2026-12-18) |
| An out-of-range `.s` branch with `-m68080` | Silently emits `.s+`, a short branch with an odd displacement byte | A valid 68080 form (decoder sheet 2026-12-28: `Bcc.B+`), but 68080 only: such code faults or branches wrong on a 68060 or older |
| `fadd fp1,fp2,fp3` (an FPU instruction with three registers) | Emits a BANK word `$7300` and the **old** FADD (`$F2xx`), without a warning | Not the new FPU encoding, which starts with `$FCxx`. No BANK on an FPU instruction (G, 2026-12-26) |

## Wrong

```asm
    tst.l   e6              ; assembles as tst.l d6
```

## Right

- Hand-encode BANK single-operand and `#imm,Rn` forms with AA = BB (see
  [bank-prefix.md](../../core/cpu-68080/bank-prefix.md)).
- Write new-FPU code in C, in GCC inline assembly, or as `dc.w` words: the GNU
  assembler of ApolloCrossDev knows the new encoding
  ([c-compiler-options.md](../c-compiler-options.md#the-fpu-instructions)).
- Write `.w` for a branch beyond -128 to +126 bytes when the code must also run
  on other CPUs; on 68080-only code vasm's `.s+` is allowed.
- Decode every hand-encoded `dc.w` back with an 080-aware disassembler and
  check its length.

## Detection

Assemble with `-L file.lst` and check:

- BANK words (`$71xx`) in front of single-operand and `#imm` instructions;
- odd displacement bytes in `.s` branches (the `.s+` form).

CI checks the rows of the table with the vasm that ApolloCrossDev ships
and the standard flags (`-m68080 -m68881 -opt-speed`). When a vasm update
changes one of these encodings, the check fails and this table needs
updating:

```asm
; kb:compile
; add.l b1,d0: a lone BANK word $71F1 (SS not 0).
; tst e6: BANK $7104 (AA only), then tst.w d6.
; add.l #imm,En: BANK $7101 (BB only).
; Out-of-range bra.s: bra.s+ with odd byte $49 (+200).
; kb:expect 71f1
; kb:expect 7104 4a46
; kb:expect 7101
; fadd fp1,fp2,fp3: BANK $7300, then the old FADD, $F2xx.
; kb:expect 6049
; kb:expect 7300 f2
; kb:expect-not fc
	section	code,code
	add.l	b1,d0
	tst	e6
	add.l	#5,e1
	fadd	fp1,fp2,fp3
	bra.s	far
	ds.b	200
far:	rts
```

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Encodings in the table above | CI | any | `kb:compile` block in Detection, vasm shipped with ApolloCrossDev |
| ApolloCrossDev ships vasm 2.0f | (SRC) | any | `vasm.c`: `_VER "vasm 2.0f"` |
| The vasm opcode table (`cpus/m68k/opcodes.h`, "apollo" entries) is a good encoding reference | (SRC) | any | vasm source |
