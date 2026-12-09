---
title: GCC 6.5 bbb pass s drops a load whose register is still read
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code]
measured_on: "Core 12895"
components: [toolchain]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, bbb, optimizer, opt_strcpy, miscompile, freetype]
related:
  - toolchain/compiler-variants.md
  - toolchain/pitfalls/gcc-bbb-propagate-moves-loop-exit.md
  - toolchain/pitfalls/gcc-bbb-shift-wrong-code.md
sources:
  - "github.com/WDrijver/ApolloOS-Port commit 1219d07c (FreeType built without bbb pass s, ApolloOS R10 issue #10), 2026-12-09"
  - "ApolloCrossDev GCC-6.50-Dev source, gcc/bbb-opts.c, function opt_strcpy"
  - "github.com/WDrijver/ApolloCrossDev pull request #41 (bbb-strcpy-skipped-reader-fix.patch, merged 2026-12-09)"
  - "github.com/WDrijver/ApolloOS-R10-Dev commit bbdc279 (FreeType built with all bbb passes again) and tag v0.9.0 (V4 test), 2026-12-09"
---

## Symptom

A pointer or value that was just loaded holds an old value, without any
warning, at `-O2` with the default `-fbbb`. In ApolloOS R10, FreeType 2.10
crashed the whole V4 as soon as glyphs were loaded with hinting: the
autohinter (`af_loader_load_glyph` in `autofit.c`) followed a stale
pointer. The same sources at `-O0`, or with `-fbbb=-`, work.

## Cause

Bebbo's bbb pass `opt_strcpy` (`-fbbb=s`) looks for

```text
move x,dN ; move dN,y ; tst dN ; bcc
```

and replaces the first three with `move x,y` (the move sets the flags).
GCC prints the branch as `jeq`; the examples below use `beq`.

Its state machine keeps the load (`x2reg`) when the instruction after the
load is another copy of `dN` that is not followed by the test: it drops that
candidate and takes the next copy of `dN` as the store. The instruction it
skipped still reads `dN`, but the load into `dN` is deleted, so that reader
gets whatever `dN` held before.

## Wrong

GCC-6.50-Dev, `-m68080 -O2`, in `af_autofitter_load_glyph`
(`af_loader_load_glyph` inlined). With `-fbbb=abcefhilmnprz0` (all passes
but `s`):

```asm
    move.l  (116,a6),d0
    move.l  d0,a0          ; a0 is used after the branch
    move.l  d0,(4,a2)
    beq     .L2104
```

With the default `-fbbb`:

```asm
    move.l  (116,a6),(4,a2)
    beq     .L2104         ; a0 still holds an older pointer
```

## Right

Use GCC-6.50-Dev installed on or after 2026-12-09, after pull request #41
(merged at 04:53 UTC). An install from before still has this bug. With
the fix, `opt_strcpy` keeps the load when a skipped copy still reads the
register; in `af_autofitter_load_glyph`:

```asm
    move.l  (116,a6),d0
    move.l  d0,a0
    move.l  d0,(4,a2)
```

With an older install, GCC-6.50-Stable or GCC-6.50-Base, compile an
affected file without pass `s`: `-fbbb=abcefhilmnprz0` keeps every other
bbb pass. `-fbbb=-` also works but turns off all bbb passes. Or reinstall
GCC-6.50-Dev.

## Detection

1. Compile with `-fbbb=+v` and look for `(s) opt_strcpy condition met`
   lines in the compiler output. The line before names the function.
2. For each such function, compile with `-S` once with the default `-fbbb`
   and once with `-fbbb=abcefhilmnprz0`. In the second output, look for a
   load `move.S x,dN`, then an instruction that reads `dN`, then
   `move.S dN,y` and a conditional branch. If the first output has
   `move.S x,y` there, the reader got a stale `dN`. The reader can also
   end up after the branch, as the second FreeType case below shows, so
   also check the code right after the branch for a read of a register
   that the first output never sets.

Most firings of the pass are correct. In a full ApolloOS R10 build the pass
fired 76 times in 4,165 compiled files. A cc1 with the fix from pull
request #41 changed the output of only one of the 51 files where it fired:
FreeType's `autofit.c`, at two places. Besides the stale `a0` above,
`af_property_get_face_globals` stored `d1`, which nothing set, instead of
the loaded value:

```asm
    move.l  (116,a2),(-4,a5)   ; default -fbbb: the load into d0 is gone
    beq     .L1951
    move.l  (12,a5),a0
    clr.l   d0
    move.l  d1,(a0)            ; d1 was never set
```

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| FreeType with hinting crashes the V4; `autofit.c` at `-O0`, or only `af_loader_load_glyph` at `-O0`, or `autofit.c` with `-fbbb=-`, does not | (M) | 12895 | Test program loading 45 glyphs of a TrueType font at size 30, one library build per bisect step |
| Of the bbb passes, `s` alone causes it: passes `r`+`s` crash, `r` alone and all passes but `s` pass | (M) | 12895 | Same test, `-fbbb=` letter sets on `autofit.c` |
| The skipped reader: the load is deleted although `move.l d0,a0` reads `d0` | (SRC) | any (compiler output) | `-S` output with and without `s`; `opt_strcpy` in `bbb-opts.c` |
| Without pass `s`, 9 TrueType fonts at sizes 11 and 30, and antialiased, load without a crash | (M) | 12895 | Same test program, library installed in LIBS:, two cold boots |
| An install with pull request #41 keeps the load in `autofit.c` with the default `-fbbb` (an install before it joins it into `move.l (116,a6),(4,a2)`) | (SRC) | any (compiler output) | ApolloOS R10 build flags plus `-fbbb=+v`, `-S` output with both installs |
| With that install and the default `-fbbb` (no workaround), FreeType loads 45 glyphs of each font without a crash, including the font of the first crash | (M) | 12895 | Same test program from LIBS: (Vera Sans 11 and 30 antialiased, Work Sans Regular 30, Dustismo Roman Regular 30, Tooney Noodle NF 30 and 11 antialiased), FTManager selecting Tooney Noodle NF at size 30; two cold boots |
| 76 firings in a full ApolloOS R10 build, all wrong code in `autofit.c` (two places) | (SRC) | any (compiler output) | `-fbbb=+v` build log; cc1 built from the GCC-6.50-Dev `bbb-opts.c` with and without the fix, `-S` output of the 51 firing files compared |
