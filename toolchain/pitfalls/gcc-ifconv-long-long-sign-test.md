---
title: GCC 6.5 at -Os tests a long long against 0 by its high half only
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, other]
measured_on: "Core 12893"
components: [toolchain]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, bbb, if-conversion, miscompile, int64, long-long, optimize-size]
related:
  - toolchain/compiler-variants.md
  - toolchain/pitfalls/gcc-bbb-stale-memory-value.md
sources:
  - "Flype44, a report of this if-conversion bug in bebbo's GCC 6.5.0b (250215183648) with -m68020, the hypothesis; checked by WDrijver 2026-12-06"
  - "WDrijver, ApolloCrossDev GCC-6.50-Dev (6.5.0b 240104120137, install of 2026-11-25): -S output and a test program run on a V4 Unicorn with Core 12893 under ApolloOS, 2026-12-06"
---

## Symptom

A test of a 64-bit value against 0 is wrong: `if (t > 0)` is false for
`t = 1500000`. There is no warning. Built with the standard flags but `-Os`
instead of `-O2`, the function below returns 0 instead of 1500 on a V4 (M).
At `-O2` it is right.

## Cause

At `-Os`, GCC's if-conversion turns the branch into a conditional assignment
and, together with the bbb pass, compares only the high 32 bits of the
`long long`: `move.l a0,d0` / `jle` (`a0` holds the high half). Any value
below 2^32 then counts as "not greater than 0". Both `-fno-if-conversion` and
`-fbbb=-` give a full 64-bit test. GCC-6.50-Dev has this bug although it
applies the bbb fixes listed in
[compiler-variants.md](../compiler-variants.md).

CI checks the wrong code on every run, so this page is updated when a
compiler fix arrives:

```c
// kb:compile
// kb:opts -Os -m68080 -m68881 -ffast-math -fomit-frame-pointer
// kb:expect move.l a0,d0
// kb:expect jle .L2
int g(int);
int e(long long t)
{
    int m = 0;
    if (t > 0)          /* tested by the high half only */
        m = t / 1000;
    return g(m);
}
```

## Wrong

```sh
m68k-amigaos-gcc -noixemul -Os -m68080 -m68881 -ffast-math -fomit-frame-pointer -c t.c
```

## Right

Build files with 64-bit comparisons at `-O2` (the standard level), or add
`-fno-if-conversion` when you need `-Os`. CI checks that this gives the full
test (`subx.l` over both halves):

```c
// kb:compile
// kb:opts -Os -fno-if-conversion -m68080 -m68881 -ffast-math -fomit-frame-pointer
// kb:expect subx.l d2,d0
int g(int);
int e(long long t)
{
    int m = 0;
    if (t > 0)
        m = t / 1000;
    return g(m);
}
```

## Detection

- Test 64-bit comparisons with values between 1 and 2^32 - 1, at the
  optimization level of the release build.
- In `-S` output, a `jle`/`jgt` right after a move of only the high word of a
  `long long` parameter.
- Compile again with `-fno-if-conversion` or `-fbbb=-`: if the result
  changes, it is this bug.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| At `-Os` the test compares the high half only (`move.l a0,d0` / `jle`) | CI | any (compiler output) | `kb:compile` block in Cause, GCC-6.50-Dev |
| `-fno-if-conversion` and `-fbbb=-` give a full test; `-O2` is right | CI, (SRC) compiler output | any | `kb:compile` block in Right; `-S` with `-fbbb=-` and at `-O2` |
| The function returns 0 for 1500000 at `-Os` and 1500 at `-O2` | (M) | Core 12893 | test program built both ways, run on a V4 Unicorn under ApolloOS, 2026-12-06 |
