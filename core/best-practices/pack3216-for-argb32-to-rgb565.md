---
title: Convert ARGB32 to RGB565 with PACK3216, four pixels per instruction
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, official]
measured_on: "Core 12895"
components: [cpu-68080]
applies_to:
  core: "Core 12895"
  os: [any]
tags: [ammx, pack3216, rgb565, argb32, pixel-conversion, pip]
related:
  - core/cpu-68080/prm/ammx/pack3216.md
  - core/pitfalls/ammx-separate-load-and-store.md
  - toolchain/pitfalls/vasm-bare-load-directive.md
  - core/best-practices/close-loops-with-dbra.md
  - core/saga-registers/pip.md
sources:
  - "Apollo 68080 Programmer's Reference Manual: PACK3216 (core/cpu-68080/prm/ammx/pack3216.md)"
  - "ApolloOS-Port test/tools/Pack3216Check.c (WDrijver, 2026-12-08), run on a V4 with Core 12895"
  - "ApolloOS-Port os/rom/intuition/dragpip.c: the 16-bit picture of a window shown as SAGA PIP 2 while it is dragged (ApolloOS R10)"
---

## Goal

Turn 32-bit ARGB pixels into 16-bit RGB565, for example for a SAGA PIP
(the PIP has 8, 15 and 16-bit formats but no 24 or 32-bit one,
[pip.md](../saga-registers/pip.md)) or a 16-bit screen: fast, and with
exactly the result of the usual shifts.

## Technique

[PACK3216](../cpu-68080/prm/ammx/pack3216.md) takes two registers of two
ARGB pixels each and writes four RGB565 pixels to memory: two loads and
one pack per four pixels, and no `store` after it
([ammx-separate-load-and-store.md](../pitfalls/ammx-separate-load-and-store.md)).
The pixels stay in order (the two of `b`, then the two of `d`); alpha is
dropped and each channel keeps its top bits (red 23-19, green 15-10, blue
7-3), the same as `((c >> 8) & $F800) | ((c >> 5) & $07E0) | ((c >> 3) & $1F)`.
Convert the last 0-3 pixels of a row in plain code.

```asm
        machine 68080
; a0 = ARGB32 source, a1 = RGB565 destination, d0 = number of 4-pixel groups
        bra.s   .next
.loop:  load    (a0)+,d2                ; pixels 0 and 1
        load    (a0)+,d3                ; pixels 2 and 3
        pack3216 d2,d3,(a1)+            ; 4 x RGB565 straight to memory
.next:  dbra    d0,.loop
        rts
```

The `machine` line keeps vasm from reading the first `load` as its LOAD
directive ([vasm-bare-load-directive.md](../../toolchain/pitfalls/vasm-bare-load-directive.md)).
In C with GCC, whose assembler has no AMMX, the same loop can be written as
inline assembler with the encodings vasm gives: `load (a0)+,d2` =
`$FE18,$0201`, `load (a0)+,d3` = `$FE18,$0301`, `pack3216 d2,d3,(a1)+` =
`$FE19,$2307`.

## Evidence

| Variant | Measurement | Core | Test setup |
|---|---|---|---|
| C, the shifts above (GCC 6.5, -O2 -m68080) | 7.6 ms for 100,003 pixels | Core 12895 | Pack3216Check, fast RAM to fast RAM |
| PACK3216 loop above (C for the last 3 pixels) | 0.93 ms for 100,003 pixels (8.2x); every one of the 100,003 results equal to the C result | Core 12895 | Pack3216Check, pseudo-random ARGB pixels |
| Inside a program: a 400x300 window read from a 32-bit screen and converted for a SAGA PIP | the drag start of ApolloOS R10's PIP window drag 20 ms -> 6 ms (with one other change) | Core 12895 | DragBench, input.device events |

## When not to use

- For 1R5G5B5 (15-bit) output: PACK3216 gives RGB565 only.
- When the 16-bit result should be dithered or rounded: it truncates.
- For a handful of pixels: the plain shifts are simpler.
