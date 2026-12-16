---
title: "A C global named status fails in GNU as: symbol already defined"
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
tags: [gcc, gas, binutils, symbol, status, build-error, m68k]
sources:
  - "lessons/2026-12-apolloos-r10-rad.md"
  - "ApolloOS-R10-Dev Prefs/RAD build with ApolloCrossDev GCC-6.50-Dev, 2026-12-15"
---

## Symptom

A C file that is valid C fails to assemble with the ApolloCrossDev
toolchain (`~/ApolloCrossDev/Compilers/GCC-6.50-Dev`):

```text
Error: symbol `status' is already defined
```

(M, 2026-12-15) It happened in the ApolloOS R10 Prefs/RAD program, which had
a file-scope variable named `status`.

## Cause

The name clashes inside the m68k GNU assembler with a name it already
knows. The C code is not at fault, so the compiler gives no warning; only
the assembler step fails. Which other names trigger it has not been
measured.

## What to do

Rename the variable (Prefs/RAD uses `statusmsg`), or make it `static` with
a name prefixed by the module. When an assembler error names a symbol that
appears once in your C source, suspect a clash like this first.
