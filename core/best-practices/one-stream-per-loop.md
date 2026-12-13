---
title: One copy or clear stream per loop; run loops one after the other
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, loops, streaming, prefetch, memclr, memcpy, clr16, move16, gunnar]
related:
  - core/cpu-68080/coding-guidelines.md
  - core/best-practices/memory-access-patterns.md
  - core/best-practices/close-loops-with-dbra.md
  - core/cpu-68080/new-instructions-core-12893.md
sources:
  - "Gunnar (core developer), addition to the coding guidelines: Optimise code for streaming, relayed by WDrijver, 2026-12-13 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt from http://apollo-core.com/coding.txt, retrieved 2026-12-04, coding rules 4 and 9"
---

## Goal

Memory throughput: "coding in streams is good for performance" (G,
2026-12-13). The memory streaming unit predicts one access stream well;
several streams in parallel can confuse it (G, coding rule 9).

## Technique

Give each memory region its own loop, with a single copy or clear
instruction in it. To work on two or more regions, run those loops one
after the other (G, 2026-12-13):

- DO two or more streaming loops, each with a single copy/clear
  instruction, one after the other.
- DON'T combine several separate copy/clear instructions on different
  regions in one loop.

Clear one frame. A0 points to the frame, D0 holds the frame size in 16-byte
blocks (size / 16). The loop is the guidelines' general-purpose form: counter
in a data register, `bra.s` to the `dbra.l` at the end, so D0 = 0 clears
nothing (coding rule 4):

```asm
ClearFrame:
        bra.s   .go
.loop:  dc.w    $0E58,$081E     ; clr16 (a0)+: 16 bytes, the only stream
.go:    dbra.l  d0,.loop        ; 32-bit counter in D0
        rts
```

Clear two frames of the same size: one loop per frame, one after the other.
A0 and A1 point to the frames, D0 holds the size in 16-byte blocks:

```asm
ClearTwoFrames:
        move.l  d0,d1           ; same count for the second frame
        bra.s   .go1
.loop1: dc.w    $0E58,$081E     ; clr16 (a0)+: first frame
.go1:   dbra.l  d0,.loop1
        bra.s   .go2
.loop2: dc.w    $0E59,$081E     ; clr16 (a1)+: second frame
.go2:   dbra.l  d1,.loop2
        rts
```

Not like this: two clear instructions on two regions in one loop make two
streams in parallel (DON'T):

```asm
ClearTwoFramesMixed:
        bra.s   .go
.loop:  dc.w    $0E58,$081E     ; clr16 (a0)+
        dc.w    $0E59,$081E     ; clr16 (a1)+: second stream in the same loop
.go:    dbra.l  d0,.loop
        rts
```

The same holds for copies: one `move16 (a0)+,(a1)+` loop per region pair,
one after the other, not two MOVE16 instructions on different regions in one
loop.

CLR16 is written as `dc.w` because the assemblers do not know it yet:
`$0E58,$081E` is `clr16 (a0)+` and `$0E59,$081E` is `clr16 (a1)+`
([new-instructions-core-12893.md](../cpu-68080/new-instructions-core-12893.md)).
CLR16 clears 16 bytes at any alignment and leaves the CCR alone. It is the
guidelines' recommended memory clear ("use CLR8 and CLR16 instructions for
memory clears", guidelines for AI, item 6).

## Evidence

| Variant | Measurement | Core | Test setup |
|---|---|---|---|
| One stream per loop, loops one after the other | Recommended | any | Statement (G, 2026-12-13) |
| Several streams in one loop | Can confuse the memory streaming unit | any | Statement (G, coding rule 9) |

Not measured on a V4 yet.

## When not to use

The rule is about separate copy or clear streams. A loop that must read two
regions together, such as comparing them, cannot be split; Gunnar's advice
there is only to avoid it where you can (coding rule 9).
