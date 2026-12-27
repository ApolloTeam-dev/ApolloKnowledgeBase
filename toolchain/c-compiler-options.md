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
tags: [gcc, flags, libnix, clib2, linking]
related:
  - toolchain/index.md
  - toolchain/target-os-headers.md
  - toolchain/project-makefile.md
sources:
  - "github.com/WDrijver/ApolloCrossDev Projects/_makefiles/Makefile"
  - "WDrijver (ApolloCrossDev maintainer), 2026-11-02"
  - "Project lesson 2026-11-akb-verification"
  - "Flype44, reports on C11 atomics and on ULONG with printf, the hypotheses; checked by WDrijver 2026-12-06 with ApolloCrossDev GCC-6.50-Dev (-Wall at -std=gnu89/gnu99/c99/gnu11 and the default, links with and without -latomic)"
---

## Summary

Compile C with `m68k-amigaos-gcc` and C++ with `m68k-amigaos-g++`, using
`-O2 -m68080 -m68881 -ffast-math -fomit-frame-pointer` and the libnix
runtime (`-noixemul`). Link with `m68k-amigaos-gcc` and the same flags.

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

### C runtime

| Runtime | Option | Include path |
|---|---|---|
| libnix (default) | `-noixemul` | `<prefix>/m68k-amigaos/libnix/include` |
| clib2 | `-mcrt=clib2` | `<prefix>/m68k-amigaos/clib2/include`, not installed by the GCC-6.50 scripts |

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

GCC picks the libraries by CPU and FPU options (multilib). `-m68080`, with
or without `-m68881`, links the base libraries (multilib folder `.`), not
the `libm020` or `libm020/libm881` builds (SRC: `m68k-amigaos-gcc
-print-multi-directory` and `-print-multi-lib`, GCC-6.50-Dev).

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
- DON'T mix objects built with and without `-m68881`, and link with the same
  flags you compile with.
