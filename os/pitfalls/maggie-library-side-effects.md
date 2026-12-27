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
tags: [maggie, fpcr, rounding, d8-d31, apollo-bit, bank, fpu]
related:
  - os/libraries/maggie-library.md
  - core/cpu-68080/prm/apollo-bit.md
  - core/cpu-68080/bank-prefix.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 15.2"
  - "maggie.library source, github.com/RMortenB/MaggieLibrary, commit 64c78ef (2026-08-17)"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Project lesson 2026-12-fpu-bank-core-12969"
---

## Symptom

After the first frame drawn with maggie.library:

- every FP-to-integer conversion in your own code truncates;
- values you kept in D8–D31 are gone;
- with the OS running, a task switch in the middle of a draw corrupts the
  frame;
- on a machine without Maggie, nothing is drawn and nothing reports why;
- the matrix routines give wrong numbers, without an exception.

## Cause

- **FPCR is left at round-to-zero.** `magBeginScene` (and library init) set
  FPCR bits 5–4 to RZ in **your** task and do not restore them (SRC).
- **D8–D31 are destroyed.** The raster and setup code use them as FPU
  registers (SRC). d0/d1/a0/a1 are
  scratch as usual.
- **The library uses D8–D31 but never sets the Apollo bit** (SR bit
  11), so on AmigaOS a task switch during a draw loses them.
- **No hardware check:** `hasMaggie` is hard-wired to 1 (a TODO in the
  source). Without a bound texture, nothing is drawn (`CanDraw`).
- **Scene lock:** `magBeginScene`/`magEndScene` take a library-wide
  semaphore and reset the matrices, lights, depth state and draw mode.
- **BANK-prefixed FPU instructions:** about 470 in the setup and raster
  assembler, for example `$7905 $F200 $0220`. FPU instructions never take BANK
  (G, 2026-12-26) and the core ignores the prefix: in test runs, the library's own `LoadMatrix` and `TransformH`
  gave four wrong results out of four. A complete program was not tested.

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
SetSR(0x800, 0x800);             /* Apollo bit: keep D8-D31 across task switches */
magBeginScene();
draw_scene();
magEndScene();
SetFPCR(fpcr);                   /* restore your rounding mode */
```

- Keep nothing in D8–D31 across a `mag*` call.
- Check for a V4 yourself before using the library.
- Wrap each frame in `magBeginScene`/`magEndScene`. Under a full takeover you
  may skip them, but then FPCR is not set to RZ for you.
- The wrong numbers have no workaround in your program: the library's FPU code
  must be ported to the new encoding
  ([fpu-format.md](../../core/cpu-68080/prm/fpu/fpu-format.md)). Version 4.0
  (9 September 2026) does not have that. Never work around these side effects by
  programming the Maggie registers yourself (WDrijver, 2026-12-21).

## Detection

Read FPCR before and after a scene. Test D8–D31 across a `mag*`
call. Run a draw with other tasks active.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| FPCR set to RZ and not restored; D8–D31 clobbered; Apollo bit not set; `hasMaggie` = 1 | (SRC) | any | maggie.library source, commit 64c78ef |
| The windowed sample sets the Apollo bit with `SetSR(0x800, 0x800)` | (SRC) | any | samples/Windowed |
| No BANK on FPU instructions; always use the new FPU encoding | (G, 2026-12-26) | any | Addition to the coding guidelines |
| `LoadMatrix` and `TransformH` give wrong results; the same maths in the new FPU encoding is right | test runs, 2026-12-26 | 128-bit design | Library routines called on their own |
