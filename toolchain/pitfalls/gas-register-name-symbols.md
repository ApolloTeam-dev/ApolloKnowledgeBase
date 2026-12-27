---
title: "With -fno-leading-underscore, C symbols named like 68k registers fail in GNU as"
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured]
measured_on: "Core 12900"
components: [toolchain]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, gas, binutils, symbol, register-names, leading-underscore, build-error, m68k, aros]
related:
  - toolchain/c-compiler-options.md
sources:
  - "Project lesson 2026-12-apolloos-r10-rad"
  - "ApolloOS-R10-Dev Prefs/RAD build and a 24-name test with ApolloCrossDev GCC-6.50-Dev, 2026-12-16"
---

## Symptom

Valid C fails to assemble with the ApolloCrossDev toolchain
(`~/ApolloCrossDev/Compilers/GCC-6.50-Dev`), with errors such as:

```text
Error: symbol `status' is already defined
Error: register value used as expression
```

(M, 2026-12-16) It happened in the ApolloOS R10 Prefs/RAD program, which had
a file-scope variable named `status`.

## Cause

The build uses `-fno-leading-underscore`, as the ApolloOS (AROS) build
does. C symbols are then emitted without their leading `_`, and the m68k
GNU assembler reads a symbol whose name is also a register name as that
register.

(M, 2026-12-16) Test: `static int <name>; g(&<name>);` built with
`-O2 -m68080 -fno-leading-underscore`.

- Fails for: `status`, `sr`, `pc`, `usp`, `ccr`, `d0`, `a0`, `sp`, `fp`,
  `vbr`, `ssp`, `zpc`, `fpcr`, `fpsr`, `cacr`, `acr0`, `macsr`, `mask`,
  `isp`, `msp`, `pcr`, `fp0`, `mmusr`, `tc`.
- Builds for: `bpc`, and the 68080 register names `b0`, `b7`, `e0`, `e23`.
- Without `-fno-leading-underscore`, every name builds.

The C code is not at fault, so the compiler gives no warning; only the
assembler step fails.

## What to do

In code built with `-fno-leading-underscore`, never give a C symbol
(global, `static`, or function) the name of a 68k register. Rename it, for
example with a module prefix (Prefs/RAD uses `statusmsg`). When an
assembler error names a symbol that appears once in your C source, check
this list first.
