---
title: Mixed float settings and hidden soft-float break programs and libraries
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [source-code]
components: [toolchain]
applies_to:
  core: "any"
  os: [amigaos-3.9, amigaos-3.2]
tags: [gcc, soft-float, hard-float, m68881, libnix, printf, nostartfiles]
related:
  - toolchain/c-compiler-options.md
  - toolchain/best-practices/gcc-code-generation-for-68080.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rules 19 and 21) and 9.1-9.2"
  - "WDrijver/gcc, gcc/config/m68k/m68k.c (branch gcc-6-base-amiga): no 680x0 CPU option sets FL_68881 for the AmigaOS target"
  - "Project lesson 2026-11-akb-verification"
  - "github.com/WDrijver/ApolloCrossDev pull request #47 (merged 2026-12-29)"
  - "Flype44, a report that soft-float doubles need -lm, the hypothesis; checked by WDrijver 2026-12-06 with ApolloCrossDev GCC-6.50-Dev (-m68080 without -m68881, linked with and without -lm)"
---

## Symptom

- `printf` prints garbage for doubles, while the calculations are right.
- A library built with `-nostartfiles` crashes (CHK error) on some inputs
  only, for example when a ReplayGain value has to be computed.
- C code with floats runs slowly although it targets the 68080.
- A `long double` is wrong between two files of one program.

## Cause

- For the AmigaOS target, `-m68080` alone does **not** turn on the FPU: no
  680x0 CPU option does (SRC). Hardware floating point comes from `-m68881`.
  `-m68080` alone compiles float work into soft-float calls such as
  `__mulsf3` (CI check below).
- Objects built with different float settings, linked together (for example
  `-m68080` objects with a libnix `printf` built for the other setting), pass
  doubles in a way the other side does not expect.
- `long double` has 64 bits with the new FPU instructions (the default) and
  96 bits with `-mno-new-fpu`, so objects of the two kinds don't fit together.
- Any `double` or `exp()` in a `-nostartfiles` library pulls in `__divdf3`
  and friends, which call mathieeedoub* libraries through a base that was
  never opened.

## Wrong

```sh
m68k-amigaos-gcc -noixemul -O2 -m68080 -c lib.c         # soft-float
m68k-amigaos-gcc -noixemul -O2 -m68080 -m68881 -c app.c  # hard float
m68k-amigaos-gcc lib.o app.o -noixemul -o app            # mixed
```

## Right

- Compile **and** link everything with the same flags, including `-m68881`:
  the standard set is in [c-compiler-options.md](../c-compiler-options.md). The
  same goes for `-mno-new-fpu`.
- Keep library code (`-nostartfiles`) integer (fixed point), and check its
  objects for soft-float symbols.
- Write FPU kernels in assembler when you need full control over the FPU
  code.

## Detection

- `m68k-amigaos-nm *.o | grep -E '__(add|sub|mul|div)[sd]f3|__floatsi|__fix'`
  lists objects that use soft-float.
- A link that fails with `undefined reference to __adddf3` or `__muldf3`
  means soft-float double code: libnix needs `-lm` for those routines. If
  you did not intend soft float, add `-m68881` instead.
- Compile one float function with `-S` and check for `fmul`/`fadd` instead
  of calls.

CI checks both cases on every run. With the standard flags
(`-m68080 -m68881`) GCC emits an FPU multiply:

```c
// kb:compile
// kb:expect fmul.s
// kb:expect-not ___mulsf3
float scale(float a, float b) { return a * b; }
```

With `-m68080` alone it calls the soft-float routine:

```c
// kb:compile
// kb:opts -O2 -m68080 -ffast-math -fomit-frame-pointer
// kb:expect ___mulsf3
// kb:expect-not fmul
float scale(float a, float b) { return a * b; }
```

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| `-m68080` alone emits soft-float calls; with `-m68881` it emits `fmul.s` | CI `kb:compile` check | any | GCC `-S` output, blocks above |
| No 680x0 CPU option sets the FPU flag for AmigaOS; `-m68881` sets hard float explicitly | (SRC) | any | GCC source, `m68k.c` |
