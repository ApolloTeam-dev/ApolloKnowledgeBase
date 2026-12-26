---
title: xadmaster 13, C++ exceptions and wmemcpy with GCC 6.5 on the V4
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code]
measured_on: "Core 12900"
components: [toolchain, libraries]
applies_to:
  core: "any"
  os: [any]
  mode: [os-friendly]
tags: [gcc, c++, exceptions, eh_frame, abort, libnix, wmemcpy, wchar_t, unrar]
related:
  - toolchain/c-compiler-options.md
  - toolchain/pitfalls/libnix-precision-string-zero.md
sources:
  - "ApolloTeam-dev/xadmaster, pull request 2: libxad/amiga/source/unrar/xad/client.c (fix_eh) and runtime.c (wmemcpy), 2026-12-22"
  - "WDrijver, the two test programs below, built with ApolloCrossDev GCC-6.50-Dev (6.5.0b 240104120137), run on a V4 UniCorn with Core 12900 under ApolloOS R10, 2026-12-22"
---

## Project

[xadmaster](https://github.com/ApolloTeam-dev/xadmaster), December 2026: the
xadmaster.library 13 source built with ApolloCrossDev for the V4, with a new
RAR client made from the C++ source of UnRAR 7.3.3. UnRAR reports every
damaged archive with a C++ exception and handles names as `wchar_t`, so both
compiler problems below came up.

## What went well

- 240 damaged RAR archives as a test set: with good archives alone the
  exception problem would not have shown.
- Reading the exception tables out of the finished file on the PC gave the
  cause without one more crash on the V4.

## What went wrong

### An exception ends in abort()

GCC puts the exception tables (`.eh_frame`) of each object file in the text
section, behind `.align 2`: any even address. A table that uses a personality
routine (a function with a destructor to run, or a `catch`) has a pointer to
that routine, written as `DW_EH_PE_aligned` (`$50`): the reader first skips to a
multiple of 4. The size of this field in the table (the augmentation length)
is fixed when compiling, and is only right when the table starts at a multiple
of 4. At the other even addresses it can be 2 too small. The unwinder then
runs the last two bytes of this field, `$50 $50`, as instructions: twice
"advance 16 bytes". So it is 32 bytes too far in every function that uses the
table, and does not see the stack frame of a function that is left by a call in
its first 32 bytes. It finds no handler, and `abort()` is called.

Where a table lands depends on the size of all code before it. One more
instruction somewhere can break or repair a program, and the tables in the
compiler's own `libstdc++` are affected too.

```cpp
#include <stdio.h>

struct Guard { ~Guard() { printf("destructor\n"); } };

static __attribute__((noinline)) void thrower(int n)
{
  if (n > 0)
    throw n;
  printf("no throw\n");
}

static __attribute__((noinline)) void middle(int n)
{
  Guard g;              /* needs a cleanup, so the table names a personality */
  thrower(n);           /* a call in the first 32 bytes of the function */
}

int main(int argc, char **argv)
{
  (void)argv;
  printf("start\n");
  try { middle(argc); }
  catch (int n) { printf("caught %d\n", n); }
  return 0;
}

#ifdef PAD
/* two bytes more code in front of the exception table of this file */
__asm__("\t.text\n\tnop");
#endif
```

Build it twice, with and without `-DPAD`. `eh0` prints "start", "destructor"
and "caught 1"; `eh2` prints "start" and "Program aborted":

```sh
m68k-amigaos-g++ -noixemul -m68080 -O2 -fno-toplevel-reorder eh.cpp -o eh0
m68k-amigaos-g++ -noixemul -m68080 -O2 -fno-toplevel-reorder -DPAD eh.cpp -o eh2
```

The way around it in xadmaster: before the tables are registered
(`__init_eh()`), walk the list `___EH_FRAME_BEGINS__` and write the right
length into each table that has `$50` as pointer encoding. That is `fix_eh()`
in `client.c`; it also repairs the tables of `libstdc++`. A repair in the
compiler (`.align 4` before `__EH_FRAME_BEGIN__`, with sections that start at
a multiple of 4) would be better; it is not tried.

### wmemcpy() copies half

`wchar_t` is 4 bytes, but libnix's `wmemcpy(d, s, n)` copies `n * 2` bytes.
The second half of the target keeps its old contents.

```c
#include <stdio.h>
#include <wchar.h>

int main(void)
{
  static const wchar_t src[4] = { 'A', 'B', 'C', 'D' };
  wchar_t dst[4] = { '?', '?', '?', '?' };
  size_t n = 4;
  int i;

  __asm__ volatile ("" : "+d" (n));     /* keep the call to wmemcpy() */
  wmemcpy(dst, src, n);
  printf("sizeof(wchar_t) %d: ", (int)sizeof(wchar_t));
  for (i = 0; i < 4; i++)
    printf("%c", (char)dst[i]);
  printf("\n");
  return 0;
}
```

Use `memcpy(d, s, n * sizeof(wchar_t))`. C++ code reaches `wmemcpy()` through
`std::wstring` too, so a program with wide strings needs its own `wmemcpy()`
that is linked before libnix.

## What the AI got wrong

- It took the first `abort()` for a mistake in its own replacement of the C++
  runtime and looked there, because it assumed that exceptions of a released
  GCC work.
- It assumed that `.align 2` in the compiler's output means 4 bytes, as in the
  syntax of other targets. Here it is 2 bytes.
- Its first version of the test program above had the wrong table and still
  worked, because the call came later in the function. Only running it on the
  V4 showed that the explanation was incomplete.
- It put wrong hard link names in RAR archives down to its own handling of
  names before it tested the library function.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| `eh0` (table at offset `$1F8`) catches the exception; `eh2` (table at `$1FA`, 2 bytes more code, otherwise the same) ends with return code 127 and "Program aborted" | (M) 2026-12-22 | Core 12900 | the test program above, one run each, V4 UniCorn, ApolloOS R10 |
| The length in the table is 8 in both files, but the field takes 10 bytes in `eh2` | (SRC) the linked files | any | the bytes of the table, read on the PC |
| `wmemcpy()` of 4 characters over "????" gives "AB??", with `sizeof(wchar_t)` 4 | (M) 2026-12-22 | Core 12900 | the test program above, V4 UniCorn, ApolloOS R10 |
| In the RAR client 13 of the 37 exception tables had a wrong length, some of them from `libstdc++`; with `fix_eh()` all 37 are read right | (SRC) xadmaster `client.c` | any | a script that walks the tables in the linked file on the PC |
| With `fix_eh()` 240 damaged RAR archives end in an error message, without an abort | (M) 2026-12-22 | Core 12900 | xadUnFile on each archive, V4 UniCorn, ApolloOS R10 |

## Candidates for distillation

- `toolchain/pitfalls/gcc-cpp-exceptions-abort.md`: the exception tables, with
  the test program and the way around it.
- `toolchain/pitfalls/libnix-wmemcpy-half.md`: `wmemcpy()`.
- A repair of both in ApolloCrossDev itself; then the two files say from
  which version they no longer apply.
