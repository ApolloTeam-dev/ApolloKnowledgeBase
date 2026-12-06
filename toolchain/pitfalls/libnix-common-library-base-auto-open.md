---
title: A library base declared without a value makes libnix open that library before main()
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code, other]
measured_on: "Core 12893"
components: [toolchain, libraries]
applies_to:
  core: "any"
  os: [any]
tags: [libnix, gcc, fcommon, fno-common, library-base, auto-open, startup]
related:
  - toolchain/c-compiler-options.md
  - toolchain/project-makefile.md
sources:
  - "Flype44, a report that a file-scope library base made a program fail to start, the hypothesis; checked by WDrijver 2026-12-06"
  - "WDrijver, ApolloCrossDev GCC-6.50-Dev (install of 2026-11-25): -S output, m68k-amigaos-nm of m68k-amigaos/lib/libstubs.a, and a test program run on a V4 Unicorn with Core 12893 under ApolloOS, 2026-12-06"
---

## Symptom

A program refuses to start with "<name>.library failed to load" and return
code 20, before `main()` runs, although it only declares a library base and
means to open the library itself (or not at all). On a system that has the
library, the program starts, and the library is opened even when the program
never uses it.

## Cause

`struct Library *TranslatorBase;` at file scope without a value is a
tentative definition. GCC 6.5 puts it in COMMON (`.comm`), because `-fcommon`
is its default. libnix's `libstubs.a` holds one member per library (73 bases)
that defines the base and opens the library at start-up, for example
`translator.o` with `_TranslatorBase` (SRC). The linker resolves the COMMON
symbol with that member, so the program now opens the library before `main()`
and quits when it is missing.

With `-fno-common` the declaration is a definition in the program's own
`.bss`, and the libnix member is not linked. CI checks both:

```c
// kb:compile
// kb:expect .comm _TranslatorBase,4
struct Library;
struct Library *TranslatorBase;     /* COMMON: libnix's opener gets linked */
int has_translator(void) { return TranslatorBase != 0; }
```

```c
// kb:compile
// kb:opts -O2 -m68080 -m68881 -ffast-math -fomit-frame-pointer -fno-common
// kb:expect-not .comm _TranslatorBase
struct Library;
struct Library *TranslatorBase;     /* the program's own .bss */
int has_translator(void) { return TranslatorBase != 0; }
```

## Wrong

```c
#include <exec/types.h>

struct Library *TranslatorBase;     /* opened by libnix before main() */

int main(void)
{
    /* never reached on a system without translator.library */
    return 0;
}
```

## Right

- Compile with `-fno-common`, or give the base a value:
  `struct Library *TranslatorBase = NULL;`. Then open the library yourself
  with `OpenLibrary()` and handle its absence.
- When you do want libnix to open a library before `main()`, declare the base
  `extern` and link it from libnix on purpose.

## Detection

- `m68k-amigaos-nm program | grep Base`: a base you meant to own appears as
  defined by a libnix member.
- The program's start fails with "... failed to load" before any of its own
  output.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Without a value the base is COMMON (`.comm _TranslatorBase,4`); with `-fno-common` it is the program's `.bss` | CI | any (compiler output) | `kb:compile` blocks in Cause |
| `libstubs.a` member `translator.o` defines `_TranslatorBase`; 73 bases in all | (SRC) | any | `m68k-amigaos-nm m68k-amigaos/lib/libstubs.a`, GCC-6.50-Dev |
| Default build: "translator.library failed to load", return code 20, `main()` not reached; `-fno-common`: `main()` reached | (M) | Core 12893 | test program, V4 Unicorn under ApolloOS (no translator.library installed), 2026-12-06 |
