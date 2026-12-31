---
title: Get the most from GCC 6.5 on the 68080
type: best-practice
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [source-code]
components: [toolchain, cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, m68080, code-generation, portable, assembler, fpu]
related:
  - toolchain/c-compiler-options.md
  - toolchain/pitfalls/float-settings-mismatch.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 9.1 and 15.1"
  - "github.com/WDrijver/ApolloCrossDev pull request #47 (merged 2026-12-29)"
  - "github.com/WDrijver/ApolloCrossDev pull requests #60 to #62, #66 and #74 (merged 2026-12-30 and 2026-12-31)"
---

## Goal

Speed with GCC 6.5 (ApolloCrossDev), and knowing where hand-written assembler
pays off.

## Technique

- **`-m68080`** (and `-mtune=68080`) makes GCC emit 080-only integer opcodes
  (`addiw.l`, `cmpiw.l`, `dbra.l`, `moviw.l`, `move16`, `clr16`). The
  binary then crashes on 68020/030 and under emulators; no switch turns this
  off.
- **FPU**: `-m68080` alone gives soft-float; add `-m68881` for FPU code
  (see [float-settings-mismatch.md](../pitfalls/float-settings-mismatch.md)).
  GCC writes the new FPU encoding with three operands, on FP0-FP7. For code with
  many float values, add `-mnew-fpu-regs=32`
  ([c-compiler-options.md](../c-compiler-options.md#the-fpu-instructions)).
- **Float-heavy C with `-std=c11`**: add `-fexcess-precision=fast`.
  `-std=c11` alone forces `-fexcess-precision=standard`, which rounds every
  float temporary through a Dn; in maggie.library that caused about 1320
  spills of 12-byte values (SRC).
- **Libraries that may run on other CPUs**: check AttnFlags bit 10 (68080) in
  LibInit, and build that object with `-m68020`. CI checks that `-m68020`
  emits none of the 080-only opcodes that `-m68080` gives for the same code
  (see [compiler-variants.md](../compiler-variants.md)):

```c
// kb:compile
// kb:opts -O2 -m68020 -fomit-frame-pointer
// kb:expect cmp.l #1000,
// kb:expect-not cmpiw
// kb:expect-not addiw
// kb:expect-not dbral
// kb:expect-not moviw
// kb:expect-not move16
struct block { long v[8]; };
void copy(struct block *d, const struct block *s) { *d = *s; }
long k(void) { return 1000; }
int is_k(long x) { return x == 1000; }
void add_k(long *p) { *p += 1000; }
long sum(const long *p, long n)
{
    long s = 0, i;
    for (i = 0; i < n; i++)
        s += p[i];
    return s;
}
```

- **Portable builds**: one code base can ship a 68020 build (`-m68020`, soft
  float at compile and link time, assembler limited to 68020) and an 080
  build.

## Evidence

No speed measurements are recorded. The code generation claims for
`-m68020` are checked by the `kb:compile` block above in CI.

## When not to use

- A `-m68080` binary does not run on other CPUs or emulators: keep a 68020
  build if the program must run elsewhere.
