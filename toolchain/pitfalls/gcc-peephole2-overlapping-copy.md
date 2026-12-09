---
title: GCC 6.5 peephole2 merges two overlapping byte copies into one word copy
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
tags: [gcc, peephole2, optimizer, miscompile, zlib, memcpy, overlap]
related:
  - toolchain/compiler-variants.md
  - toolchain/pitfalls/gcc-bbb-strcpy-skipped-reader.md
sources:
  - "github.com/WDrijver/ApolloCrossDev pull request #40 (m68k-peephole2-overlap-copy-fix.patch, merged 2026-12-09)"
  - "ApolloCrossDev GCC-6.50-Dev source, gcc/config/m68k/m68k.md, the peephole2s after ';; combine post_inc if possible (a0)+,(a1)+'"
  - "github.com/WDrijver/ApolloOS-R10-Dev commit bbdc279 (zlib built without -fno-peephole2) and tag v0.9.0 (V4 test), 2026-12-09"
---

## Symptom

A loop that copies bytes from one place in a buffer to a place a little
further on gives wrong data at `-O2`, without any warning. In ApolloOS R10,
zlib 1.2.11 decoded some deflate streams wrongly: PNGs failed in
png.library with "IDAT: incorrect data check". The same source at `-O1`, or
with `-fno-peephole2`, is correct. It is not specific to the 68080: the
pass is part of the generic m68k back end (`-m68020`, `-m68060` and
`-m68080`, also at `-Os`).

## Cause

Four peephole2s in `m68k.md` merge two consecutive memory-to-memory copies
into one copy of twice the size:

```text
move.b (a1)+,(a0)+          ->   move.w (a1)+,(a0)+
move.b (a1)+,(a0)+
```

(also `.w` + `.w` to `.l`, and the variants whose second copy uses a plain
`(a0)` or `(a1)`). The wide move reads both halves before it writes
either. When the destination is one element ahead of the source, the
original code reads the byte it has just written; the merged code reads
the old byte. An LZ match copy with distance 1 or 2, as in zlib's
`inflate_fast` (`inffast.c`), is exactly that case.

## Wrong

GCC-6.50-Dev before pull request #40, `-O2 -m68080`:

```c
unsigned char *lzcopy(unsigned char *out, unsigned dist, unsigned len)
{
    unsigned char *from = out - dist;
    while (len > 2) {
        *out++ = *from++;
        *out++ = *from++;
        *out++ = *from++;
        len -= 3;
    }
    if (len) {
        *out++ = *from++;
        if (len > 1)
            *out++ = *from++;
    }
    return out;
}
```

```asm
; kb:no-assemble (GCC output: jhi, cmpiw.l are GCC spellings)
.L3:
    move.b  (a1)+,(a0)+
    subq.l  #3,d0
    move.w  (a1)+,(a0)+     ; reads from[1..2] before it writes out[1]
    cmpiw.l #2,d0
    jhi     .L3
```

## Right

Use GCC-6.50-Dev installed on or after 2026-12-09, after pull request #40
(merged at 06:50 UTC). The peephole2s now merge two copies only when the
store of the first cannot change what the second reads (`true_dependence`),
so copies between separate objects (struct fields, two arrays) are still
merged:

```asm
; kb:no-assemble (GCC output: jhi, cmpiw.l are GCC spellings)
.L3:
    move.b  (a1)+,(a0)+
    subq.l  #3,d0
    move.b  (a1)+,(a0)+
    move.b  (a1)+,(a0)+
    cmpiw.l #2,d0
    jhi     .L3
```

With an older install, GCC-6.50-Stable or GCC-6.50-Base, compile the
affected file with `-fno-peephole2`, or reinstall GCC-6.50-Dev.

## Detection

1. Compile the suspect file with `-S` and look for a word or long copy
   between two post-increment pointers: `move.w (aN)+,(aM)+` or
   `move.l (aN)+,(aM)+` where the C source copies bytes (or words).
2. Compile it again with `-fno-peephole2`. If the wide copy becomes two
   narrow ones, the peephole2 merged them; check whether the two pointers
   can be closer than the merged size (source and destination in the same
   buffer).
3. The reproducer above shows whether an install has the fix: one
   `move.w (a1)+,(a0)+` means it does not.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| The four peephole2s merge two copies without an overlap check | (SRC) | any (compiler output) | `m68k.md`; `-S` output of the reproducer before and after pull request #40 |
| zlib's `inffast.c` gets one merged `move.w (a)+,(a)+` from an install before #40, none from one after it | (SRC) | any (compiler output) | ApolloOS R10 build flags, `-O2 -m68080`, `-S` output with both installs |
| Built with an install after #40 and without `-fno-peephole2`, zlib inflate gives the same output as a reference zlib, also in 61-byte input pieces | (M) | 12895 | ApolloOS R10 test tool ZBench (`test/tools/ZBench.c`): a 1920x1080 and a 1280x720 RGBA image stream, whole and with CHUNK=5761 CHUNKIN=61, VERIFY; two cold boots |
| PNGs decode correctly through png.library and z1.library built that way | (M) | 12895 | ApolloOS R10 test tool PngLoad: adler32 of the decoded rows of three PNGs equal to a decode on the host |
