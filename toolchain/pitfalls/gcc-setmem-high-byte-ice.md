---
title: GCC 6.5 crashes on memset with a fill byte of 0x80 or more and a constant length
type: pitfall
owner: slaapliedje
status: draft
origin: ai-assisted
basis: [source-code, other]
components: [toolchain]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, memset, setmem, ice, internal-compiler-error]
related:
  - toolchain/compiler-variants.md
  - toolchain/c-compiler-options.md
sources:
  - "github.com/WDrijver/amiga-gcc branch amiga-gcc-stable, gcc/config/m68k/m68k.c, m68k_emit_setmemsi (as cloned by GCC-6.50-Dev-Linux.sh, installed 2026-12-09)"
  - "Compile tests with GCC-6.50-Dev, m68k-amigaos-gcc 6.5.0b 240104120137, installed 2026-12-09; found in XScreenSaver 6.09 hacks/apple2.c"
---

## Symptom

At `-O1`, `-O2`, `-O3` or `-Os` the compiler stops on a `memset` whose
fill value and length are both constants, when the fill byte is 0x80 or
more (also `-1` or `-128`):

```text
internal compiler error: in extract_insn, at recog.c:2297     (-m68080)
internal compiler error: in do_SUBST, at combine.c:732        (-m68020, -m68060)
```

It happens for lengths of 2 to 10367 bytes. From 10368 bytes on, GCC calls
the library `memset` instead. A fill byte of 0x7F or less always compiles,
and so does `-O0`.

## Cause

GCC expands such a `memset` inline through the `setmemsi` pattern, in
`m68k_emit_setmemsi` (`gcc/config/m68k/m68k.c`, from Bebbo's amiga-gcc).
That function loads the fill word with

```c
emit_move_insn (src, GEN_INT (value * 0x1010101));
```

For a byte of 0x80 or more, `value * 0x1010101` is above `INT_MAX`, and the
result is not a valid SImode constant: GCC requires a `CONST_INT` to be
sign-extended from its mode (`gen_int_mode`). Combine asserts on it
(`do_SUBST`), or no instruction pattern matches it (`extract_insn`). The
function gives up when it would need more than 160 loop passes of 64
bytes, hence the limit at 10368 bytes.

With `-m68000` and a byte-aligned destination the function stores single
bytes through `(signed char) value`, which is valid, and doesn't crash.

GCC-6.50-Dev, -Stable and -Base all clone the same amiga-gcc branch, and
none of the Apollo patches changes this function. Only GCC-6.50-Dev was
tested.

## Wrong

```c
#include <string.h>

void f (unsigned char *p)
{
    memset (p, 0xA0, 8);        /* ICE at -O1 and above */
}
```

## Right

Compile the file with `-fno-builtin-memset`. GCC then calls the library
`memset`:

```c
// kb:compile
// kb:opts -O2 -m68080 -m68881 -ffast-math -fomit-frame-pointer -fno-builtin-memset
// kb:expect jsr _memset
#include <string.h>

void f (unsigned char *p)
{
    memset (p, 0xA0, 8);
}
```

In a Makefile, for the one object that needs it:

```make
apple2.o: CFLAGS += -fno-builtin-memset
```

A fill value or a length that is not a compile-time constant doesn't
crash either.

A compiler fix would build the constant in its mode. This change has not
been built or tested:

```c
emit_move_insn (src, gen_int_mode ((HOST_WIDE_INT) value * 0x1010101, SImode));
```

## Detection

One of the two errors above, on a function that calls `memset`.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| ICE for fill bytes 0x80, 0xA0, 0xFF, -1, -128 and 0x180 with lengths 2 to 10367, at -O1, -O2, -O3 and -Os, with -m68080, -m68060 and -m68020 | (other) | any | Compile test, GCC-6.50-Dev 6.5.0b 240104120137, `<string.h>`, 2026-12-09 |
| Compiles with fill 0x7F or 0x100, length 1 or 10368, -O0, -m68000, or `-fno-builtin-memset` (which calls the library `memset`) | (other) | any | Same compile test |
| `GEN_INT (value * 0x1010101)` in `m68k_emit_setmemsi`; the 160-pass limit | (SRC) | any | amiga-gcc-stable `gcc/config/m68k/m68k.c` |
