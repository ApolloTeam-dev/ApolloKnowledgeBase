---
title: C and C++ compiler options
type: reference
owner: WDrijver
status: reviewed
origin: ai-assisted
components: [toolchain, cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, flags, fpu, new-fpu, registers, regparm, move16, long-double, libnix, clib2, linking]
related:
  - toolchain/index.md
  - toolchain/target-os-headers.md
  - toolchain/project-makefile.md
sources:
  - "github.com/WDrijver/ApolloCrossDev Projects/_makefiles/Makefile"
  - "WDrijver (ApolloCrossDev maintainer), 2026-11-02"
  - "Project lesson 2026-11-akb-verification"
  - "github.com/WDrijver/ApolloCrossDev pull request #47 (merged 2026-12-29): m68k-new-fpu.patch, README.md"
  - "github.com/WDrijver/ApolloCrossDev pull requests #60 to #75 (merged 2026-12-30 and 2026-12-31): patches in Compilers/_archives/patches, ROADMAP.md, gcc --help=target"
  - "Flype44, reports on C11 atomics and on ULONG with printf, the hypotheses; checked by WDrijver 2026-12-06 with ApolloCrossDev GCC-6.50-Dev (-Wall at -std=gnu89/gnu99/c99/gnu11 and the default, links with and without -latomic)"
---

## Summary

Compile C with `m68k-amigaos-gcc` and C++ with `m68k-amigaos-g++`, using
`-O2 -m68080 -m68881 -ffast-math -fomit-frame-pointer` and the libnix
runtime (`-noixemul`). Link with `m68k-amigaos-gcc` and the same flags. FPU code
uses the new FPU encoding by default.

## Details

### Standard options

| Option | Meaning |
|---|---|
| `-O2` | Advanced optimization. Default and advised. |
| `-m68080` | Target the Apollo 68080. Default and advised. |
| `-m68881` | Use the FPU. Default and advised. **Required for FPU code:** `-m68080` alone gives soft-float (see [float-settings-mismatch.md](pitfalls/float-settings-mismatch.md)) |
| `-ffast-math` | Faster, less accurate floating-point math |
| `-fomit-frame-pointer` | Frees the frame pointer register for general use |

Other optimization levels: `-O` (basic), `-O3` (aggressive), `-Os` (small
size).

For more on code generation, see
[gcc-code-generation-for-68080.md](best-practices/gcc-code-generation-for-68080.md).

### The FPU instructions

With `-m68080` and an FPU option (`-m68881` or `-mhard-float`), GCC-6.50-Dev
writes the new FPU encoding with three operands, and links libraries built with
it (SRC). An install from before 2026-12-29 writes the old 68881 instructions.

| Option | Effect |
|---|---|
| `-m68080 -m68881` | New FPU instructions; defines `__M68K_NEW_FPU__` |
| `-mno-new-fpu` | The old 68881 instructions and their libraries, for a core without the new encoding. Pass it when compiling **and** when linking |
| `-mnew-fpu-strict` | Convert every `float` result to single precision (slower) |
| `-mnew-fpu-regs=N` | Use FP0 to FP(N-1), N from 8 (default) to 32. The OS must save FP8 and up at a task switch |
| `-mfpu-unroll=N` | Separate sums in small loops that add up FPU results, N = 2 or 4. Default 0, off. Needs `-O2` and `-ffast-math`. Integer loops are never unrolled |

- FP8-FP31 are scratch registers: a function call may change them. An `asm()`
  operand gets FP0-FP7 only.
- **`long double` is 64 bits** with the new FPU, the same as `double`, and
  96 bits with `-mno-new-fpu`. Rebuild all objects of a program together.
- Branches and sets on an FPU compare (`fbcc`, `fscc`) and moves of the FPU
  control registers stay old instructions: the new encoding has no form for them.
- `-fbaserel32` and `-resident32` have no new-FPU libraries and use the old
  instructions.
- A 68881 instruction in your own `asm()` stays as you wrote it. Test
  `__M68K_NEW_FPU__` when the source must build both ways.
- `sin()`, `exp()`, `log()` and the like are library calls.
- GCC and the GNU assembler call the new forms of FSQRT, FNEG, FABS, FINT,
  FINTRZ, FCMP and FTST `fsqrtn`, `fnegn`, `fabsn`, `fintn`, `fintrzn`,
  `fcmpn` and `ftstn`.

CI checks both forms. The default:

```c
// kb:compile
// kb:expect fmul.s
// kb:expect-not fsmul
#ifndef __M68K_NEW_FPU__
#error "the new FPU must be the default"
#endif
_Static_assert(sizeof(long double) == 8, "long double is 64 bits");
float scale(float a, float b) { return a * b; }
```

With `-mno-new-fpu`:

```c
// kb:compile
// kb:opts -O2 -m68080 -m68881 -mno-new-fpu -ffast-math -fomit-frame-pointer
// kb:expect fsmul.s
_Static_assert(sizeof(long double) == 12, "long double is 96 bits");
float scale(float a, float b) { return a * b; }
```

### Options for the 68080 integer unit

From the install of 2026-12-31 (SRC). The defaults are right for normal programs.

| Option | Default with `-m68080` | Effect |
|---|---|---|
| `-mmove16` | on | Copies and clears blocks of a known size with `move16` and `clr16`. Off: `-mno-move16` |
| `-mprivate-regparm` | on | Parameters of a function that is private to its file (static, address not taken) go in D0, D1, A0, A1, FP0 and FP1. Other functions keep the stack, so libraries and assembler code don't change. Off: `-mno-private-regparm` |
| `-mnew-data-regs=N` | 8 | Use D0 to D(N-1), N up to 32, for values of up to 32 bits. D8-D31 are scratch registers: a call may change them |

- DON'T compile interrupt code with `-mnew-data-regs` above 8: nothing saves
  D8-D31 at an interrupt. The OS must save them at a task switch.
- D8-D31 cost 2 bytes per old instruction (the BANK prefix), so
  `-mnew-data-regs=32` only pays where values would go to the stack. Measure it
  per program.
- `-mregparm=N` (N from 1 to 4) changes the calling convention of **all**
  functions. Libraries compiled without it then get wrong parameters.

```c
// kb:compile
// kb:expect move16 (a1)+,(a0)+
// kb:expect clr16 (a0)+
struct block { long v[8]; };
void copy(struct block *d, const struct block *s) { *d = *s; }
void clear(struct block *d) { *d = (struct block){{0}}; }
```

### C runtime

| Runtime | Option | Include path |
|---|---|---|
| libnix (default) | `-noixemul` | `<prefix>/m68k-amigaos/libnix/include` |
| clib2 | `-mcrt=clib2` | `<prefix>/m68k-amigaos/clib2/include` |

Pass the runtime option both when compiling and when linking.

### Include paths

The project Makefile template passes these with `-I`, with the libnix runtime
and NDK 3.2:

```sh
-I. \
-I<prefix>/m68k-amigaos/libnix/include \
-I<prefix>/m68k-amigaos/sys-include \
-I<prefix>/m68k-amigaos/ndk-include
```

For other target operating systems, see `toolchain/target-os-headers.md`.
Optional include folders: `<prefix>/m68k-amigaos/include/GL`, `.../SDL`,
`.../mui` (lower case: case matters on Linux).

Until ApolloCrossDev pull request #38 (2026-11-25) the template pointed at
`ndk32-include/Include_H`, which the GCC-6.50 scripts never create. Builds
still worked because GCC's built-in include path already holds
`ndk-include`. A Makefile copied before that date has the wrong path; the
generated code is the same.

### Extra libraries

| Library | Link options |
|---|---|
| SDL | `-lSDL -lSDL_ttf -lfreetype` |
| MUI | `-lmui` |
| Math | `-lm` |
| C11 atomics | `-latomic` (see [gcc-c11-atomics-need-libatomic.md](pitfalls/gcc-c11-atomics-need-libatomic.md)) |

GCC picks the libraries by CPU and FPU options (multilib). `-m68080 -m68881`
links the new-FPU set, `libm020/libm881/libnfpu`; a library without a copy there
comes from the parent folder (SRC: `m68k-new-fpu.patch`). Check a set of flags with
`m68k-amigaos-gcc <flags> -print-multi-directory`.

### ULONG and printf formats

With the NDK headers, `ULONG` is `unsigned int` (and `LONG` is `int`) at
GCC's default `-std=gnu11`, and also at `gnu99` and `c99`. So `-Wall` warns
on `printf("%lu", ulongValue)`: "'%lu' expects ... 'ULONG {aka unsigned
int}'". Only `-std=gnu89` makes `ULONG` an `unsigned long`. Both are 32 bits,
so the output is right; the warning is about the type. Cast to
`(unsigned long)` or use `%u`, and don't switch the language standard for
it. CI checks the type at the default standard:

```c
// kb:compile
#include <exec/types.h>
_Static_assert(__builtin_types_compatible_p(ULONG, unsigned int), "ULONG is unsigned int");
```

### Other options in the Makefile template

- `-g`: debug information. ApolloCrossDev no longer installs bgdbserver
  (since v1.2, 2026-11-08), so there is no remote debugger in the toolchain.
- `-DREGPARM=4`: ignore it. It is not part of the standard options.

### Compile and link

```sh
m68k-amigaos-gcc -noixemul -O2 -m68080 -m68881 -ffast-math -fomit-frame-pointer \
  -I<include paths> -c main.c -o main.o
m68k-amigaos-gcc main.o -noixemul -O2 -m68080 -m68881 -ffast-math -fomit-frame-pointer \
  -o program
```

## Differences from AmigaOS / AROS / 68060

- DON'T use `-m68060` or `-m68040` for Apollo V4 code. `-m68080` is the
  target, provided by the ApolloCrossDev patches.
- DON'T assume `-ffast-math` and `-fomit-frame-pointer` are optional extras.
  They are part of the standard Apollo V4 flags.

## Do / Don't

- DO use the standard options above unless the user or project says
  otherwise.
- DO use libnix (`-noixemul`) unless the project uses clib2.
- DON'T mix libnix and clib2 objects in one program.
- DON'T mix objects built with and without `-m68881`, or with and without
  `-mno-new-fpu`, and link with the same flags you compile with.
