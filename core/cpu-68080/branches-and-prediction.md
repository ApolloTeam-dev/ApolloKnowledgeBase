---
title: 68080 branches and prediction
type: reference
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, branches, prediction, btc, rts, predication]
related:
  - core/best-practices/predicated-bcc-over-one-instruction.md
  - core/best-practices/close-loops-with-dbra.md
  - core/cpu-68080/prm/integer/bcc-s-plus.md
  - core/cpu-68080/prm/integer/dbcc-l.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 2.6"
  - "Gunnar (core developer), answers to questions on the guidelines, 2026-11-03"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), fast and slow instructions"
---

## Summary

A branch misprediction is detected after the ALU stage (G). A `bcc.s` over
one instruction is executed as a conditional instruction (official). The 080
adds the branch sizes `bcc.s+` and `dbcc.l`.

## Details

### Misprediction

- A misprediction is detected after the ALU stage (G); a mispredicted RTS is
  caught there too.

### Fast and slow branches (G, coding guidelines)

- Fast, typically 1 cycle, and executed in the same cycle as other
  instructions: `bra` (`.s`, `.w`, `.l`), `bsr`, `dbra.w`/`dbra.l` (these
  as the last instruction of a group) and `rts`. `bra` is never
  mispredicted.
- Also fast, handled by the I-cache and the branch target cache early in
  the pipeline, typically 1 cycle: `jsr $abs`, `jsr d16(pc)`, `jmp $abs`,
  `jmp d16(pc)` and `rtd`.
- Slow: calculated branches such as `jmp (a0)`, `jmp 16(a1)` or
  `jsr 16(a2,d0)` are computed by the EA unit and take over 4 cycles.
- Never change or overwrite the return address on the stack: it is very bad
  practice and causes a major slowdown.

See [coding-guidelines.md](coding-guidelines.md), "Fast instructions" and
"Slow instructions".

### Predication

A `bcc.s` over **one** instruction is executed as a conditional instruction
(official, see [prm/optimizing.md](prm/optimizing.md)).

### 080 branch sizes

- `bcc.s+`: an odd displacement byte gives +128..+254 and −256..−132. −130 is
  impossible (`$FF` means `.l`). Byte = displacement − 127 forward, and
  displacement + 129 backward.
- `dbcc.l`: an odd displacement word means a 32-bit counter (displacement
  word = displacement + 1).

## Differences from AmigaOS / AROS / 68060

- Close loops with `dbra` (`dbra.l` for a 32-bit counter). Gunnar does not
  recommend `subq.l` + `bne`: `dbra` is always the recommended loop
  instruction (G, 2026-12-11).
- A `bcc.s` over one instruction becoming a conditional instruction is 68080
  specific.

## Do / Don't

- DON'T close loops with `subq.l #1,Dn` + `bne`; use `dbra` or `dbra.l` (G, 2026-12-11).
- DO call with `bsr` or `jsr $abs`/`jsr d16(pc)` where you can; a calculated
  `jmp`/`jsr` costs over 4 cycles (G).
- DON'T change the return address on the stack before `rts` (G).
