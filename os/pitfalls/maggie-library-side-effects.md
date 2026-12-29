---
title: What a maggie.library call does to your task
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, source-code]
components: [libraries, saga-3d-maggie, cpu-68080]
applies_to:
  core: "any"
  os: [amigaos-3.9]
tags: [maggie, fpcr, rounding, fp8-fp31, apollo-bit, bank, fpu]
related:
  - os/libraries/maggie-library.md
  - core/cpu-68080/prm/apollo-bit.md
  - core/cpu-68080/bank-prefix.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 15.2"
  - "maggie.library source, github.com/RMortenB/MaggieLibrary, commit 64c78ef (2026-08-17)"
  - "maggie.library source, github.com/RMortenB/MaggieLibrary, version 5.0, tag v0.5.3, commit 77448c5 (2026-12-28)"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Project lesson 2026-12-fpu-bank-core-12969"
---

## Symptom

After the first frame drawn with maggie.library:

- every FP-to-integer conversion in your own code truncates;
- values you kept in FP8–FP31 are gone;
- on AmigaOS, a task switch in the middle of a draw can corrupt the frame;
- with version 4.0, the picture stays black, without an exception.

## Cause

- **FPCR is left at round-to-zero.** `magBeginScene` (and library init) set
  FPCR bits 5–4 to RZ in **your** task and do not restore them (SRC).
- **FP8–FP31 are destroyed.** The raster and setup code use them (SRC). d0/d1/a0/a1 are
  scratch as usual.
- **The library never sets the Apollo bit** (SR bit 11), so on AmigaOS a task
  switch during a draw can lose its registers. ApolloOS always saves them.
- **Nothing bound, nothing drawn:** without a bound texture (or the vertex or
  index buffer that the call needs) a draw returns silently (`CanDraw`).
- **Scene lock:** `magBeginScene`/`magEndScene` take a library-wide
  semaphore and reset the matrices, lights, depth state and draw mode.
- **Version 4.0 puts BANK on FPU instructions.** They never take BANK
  (G, 2026-12-26), and the core ignores the prefix, so the maths is wrong.
  Version 5.0 uses the new FPU encoding on the current cores.

## Wrong

```c
magBeginScene();
draw_scene();
magEndScene();
ix = (LONG)my_float;    /* now truncates: FPCR left at RZ */
```

## Right

```c
/* GetFPCR/SetFPCR: your own helpers (fmove.l fpcr,d0 / fmove.l d0,fpcr) */
ULONG fpcr = GetFPCR();
SetSR(0x800, 0x800);             /* Apollo bit: ask AmigaOS to save the extra registers */
magBeginScene();
draw_scene();
magEndScene();
SetFPCR(fpcr);                   /* restore your rounding mode */
```

- Keep nothing in FP8–FP31 across a `mag*` call.
- Wrap each frame in `magBeginScene`/`magEndScene`. Under a full takeover you
  may skip them, but then FPCR is not set to RZ for you.
- Open version 5 or newer. The black picture of 4.0 has no workaround in your
  program. Never work around these side effects by programming the Maggie
  registers yourself (WDrijver, 2026-12-21).

## Detection

Read FPCR before and after a scene. Test FP8–FP31 across a `mag*`
call. Run a draw with other tasks active.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| FPCR set to RZ and not restored; FP8–FP31 clobbered; Apollo bit not set | (SRC) | any | maggie.library source, version 5.0, commit 77448c5 |
| The windowed sample sets the Apollo bit with `SetSR(0x800, 0x800)` | (SRC) | any | samples/Windowed |
| No BANK on FPU instructions; always use the new FPU encoding | (G, 2026-12-26) | any | Addition to the coding guidelines |
| 5.0 draws Windowed, QuadCube, ZBuffer and Lighting correctly; 4.0 leaves Windowed and ZBuffer black | test run, 2026-12-29 | 128-bit design | Samples on a V4 UniCorn under ApolloOS R10. Not tested: affine mapping, sprites, games |
