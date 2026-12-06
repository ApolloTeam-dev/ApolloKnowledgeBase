---
title: A bare `load` at the start of a vasm source is the LOAD directive, not the AMMX instruction
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [source-code]
components: [toolchain, cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [vasm, ammx, load, directive, warning-1012]
related:
  - toolchain/vasm-assembler.md
  - toolchain/pitfalls/vasm-68080-encoding-issues.md
sources:
  - "WDrijver, checks with vasm 2.0g (vasmm68k_mot of ApolloCrossDev GCC-6.50-Dev, install of 2026-11-25), 2026-12-06"
---

## Symptom

An AMMX routine does nothing, or works on other data than expected: its first
`load` is missing from the object file. vasm prints only a warning:

```text
warning 1012 in line 1 of "x.s": directive has no effect
>	load	(a0),e0
```

With `-Fhunk` (the normal object output) the build succeeds, and the object
imports a symbol named `a0`. With `-Fbin` the build fails with
"undefined symbol <a0>".

## Cause

vasm's Motorola syntax module has a `load` directive. Before the first
section, the first instruction or a `machine` line, vasm reads a `load`
without a size as that directive and its operand `(a0)` as an expression
with the symbol `a0`. Once a section is open, `load` is the AMMX instruction.
`load.q` is always the instruction. Checked with vasm 2.0g:

| Source starts with | `load (a0),e0` |
|---|---|
| `load (a0),e0` (nothing before it) | directive: no code, warning 1012 |
| `load.q (a0),e1`, then `load (a0),e0` | both are instructions (`FE10 0901`, `FE10 0801`) |
| `section code,code`, then `load (a0),e0` | instruction (`FE10 0801`) |
| `machine ac68080`, then `load (a0),e0` | instruction (`FE10 0801`) |

## Wrong

```asm
	load	(a0),e0		; first line: vasm's LOAD directive, no code
	paddusb	e1,e0,e0
	store	e0,(a1)
	rts
```

## Right

```asm
; kb:compile
; kb:expect fe10 0801 fe09 8814 fe11 8004
	section	code,code
	load	(a0),e0
	paddusb	e1,e0,e0
	store	e0,(a1)
	rts
```

Or write `load.q (a0),e0`, or start the file with `machine ac68080`.

## Detection

- Read vasm's warnings: warning 1012 "directive has no effect" on a line with
  `load` is this trap.
- Assemble with `-L listing.txt`: an instruction line without bytes.
- List the object's imports (`vobjdump`): a symbol named like a register
  (`a0`, `d1`) means vasm read a register as an expression.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| A bare `load` before any section, instruction or `machine` line is the LOAD directive (warning 1012, no code); after any of them it is the instruction | (SRC) vasm 2.0g | any (assembler output) | `vasmm68k_mot -m68080 -Fbin -L`, the four cases of the table, 2026-12-06 |
| `-Fhunk` accepts it and imports `a0`; `-Fbin` fails with "undefined symbol <a0>" | (SRC) vasm 2.0g | any | the same file with both output formats |
| The correct form gives `FE10 0801` | CI | any | `kb:compile` block in Right |
