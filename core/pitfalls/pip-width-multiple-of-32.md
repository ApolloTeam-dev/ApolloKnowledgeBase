---
title: A PIP picture is only shown right at a width that is a multiple of 32 pixels
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured]
measured_on: "Core 12895"
components: [saga-video-isabelle]
applies_to:
  core: "Core 12895"
  os: [any]
tags: [saga, pip, width, modulo, row-length, overlay]
related:
  - core/saga-registers/pip.md
  - core/pitfalls/pip-registers-do-not-read-back.md
sources:
  - "ApolloOS-R10-Dev tools/tests/amiga/PipStride.c (WDrijver, 2026-12-09), run on a V4 with Core 12895, frames from an HDMI capture"
  - "ApolloOS-R10-Dev rom/intuition/dragpip.c, commits 8ebf074 and c660f66 (the SAGA PIP window drag of ApolloOS R10, tag v0.9.3)"
---

## Symptom

A PIP shows a picture of any width, for example a window of 560 pixels,
with the DMA row length set to width × 2 and a modulo that steps to the
next row. On the screen the picture is scrambled: rows are shifted
against each other, vertical lines break into slanted dots, and below the
picture memory after the buffer appears as coloured noise. The same code
works at widths of 512 or 640 pixels, so it looks like a modulo error in
the program.

## Cause

On Core 12895 the PIP steps from row to row correctly only when the
shown width (X stop − X start) is a multiple of 32 pixels **and** the DMA
row length is exactly that width × bytes per pixel. (M) Any other width
breaks the picture, and so does a row length that differs from the shown
width, even when both are multiples of 64 bytes:

| Shown width (pixels) | DMA row length (bytes) | Picture |
|---|---|---|
| 512, 544, 576 | width × 2 | right |
| 528, 552, 556, 560, 600 | width × 2 | broken |
| 560 | 1152 | broken |
| 544 | 1152 | broken |
| 576 | 1120 | broken |

The ApolloPiP example does not run into it: its pictures are 640 pixels
wide. [pip.md](../saga-registers/pip.md) gives the row length as width ×
bytes per pixel and does not mention the limit.

These are free (M):

- **The pointer:** offsets of 2, 16, 32 and 64 bytes from a 256-byte
  aligned picture only shift the picture.
- **X start:** an odd X start (213 + 16) works.
- **X stop past the screen:** it may run past the right edge of the
  screen (tested up to 1906 on a 1280-wide screen). The picture is cut
  off at the edge and does not wrap.

## Wrong

```c
/* a 560-pixel window as PIP 2, R5G6B5, rows of 560 pixels */
*(volatile UWORD *)0xDFF3B4 = left + 560 + 16;      /* X stop             */
*(volatile UWORD *)0xDFF3BE = 0;                    /* modulo             */
*(volatile UWORD *)0xDFF3C2 = 560 * 2;              /* row length: PIP on */
```

## Right

Round the width up to a multiple of 32 pixels. Make the picture rows that
wide or wider, fill the extra columns with the format's transparent
colour, and switch transparency on (format bit 8). The PIP then shows a
multiple of 32 pixels, and the part past the window is see-through.
ApolloOS R10's window drag pads to the rounded width plus 32 pixels, so a
left clip (pointer + clipped columns × 2) still has room on the right.

```c
UWORD sw     = (560 + 31) & ~31;                    /* 576 shown           */
UWORD stride = sw + 32;                             /* pixels per row      */
/* rows: 560 window pixels, then stride - 560 pixels of $F81F (R5G6B5);
   change a window pixel that is $F81F to $F81E so it stays visible */
*(volatile UWORD *)0xDFF3BC = 0x0102;               /* R5G6B5, transparency */
*(volatile UWORD *)0xDFF3B4 = left + sw + 16;       /* X stop              */
*(volatile UWORD *)0xDFF3BE = (stride - sw) * 2;    /* modulo              */
*(volatile UWORD *)0xDFF3C2 = sw * 2;               /* row length: PIP on  */
```

## Detection

Review every write of X stop and of the DMA row length: is X stop −
X start a multiple of 32, and is the row length that width × bytes per
pixel? To test, show a grid (white lines every 64 columns, green every 32
rows) at the width in question and look at the screen output: the lines
must stay straight. A screenshot taken through the OS (ReadPixelArray)
does not show a PIP, so capture the video output.
ApolloOS-R10-Dev's `tools/tests/amiga/PipStride.c` does this for PIP 2 with the
width, row length, pointer offset and X start as arguments.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Widths 512, 544, 576 with row length width × 2 right; 528, 552, 556, 560, 600 broken | (M) | Core 12895 | PipStride, PIP 2, R5G6B5, stride 2048 bytes, one HDMI frame each |
| Row length ≠ width × 2 broken (560/1152, 544/1152, 576/1120) | (M) | Core 12895 | PipStride, as above |
| Pointer offsets 2, 16, 32, 64 bytes only shift the picture; odd X start works; X stop up to 1906 on a 1280-wide screen cut off at the edge | (M) | Core 12895 | PipStride, as above |
| Format bit 8 with `$F81F` columns shows the screen through them | (M) | Core 12895 | PipStride TRANS, as above |
| A 560 × 362 window dragged as PIP 2, padded to 576 shown pixels with a transparent right part, is shown right in the middle of the screen and past both edges | (M) | Core 12895 | ApolloOS R10 v0.9.3 window drag, HDMI frames during the drag |

Only PIP 2 and the R5G6B5 format were measured. PIP 1 has the same
register layout, but its limit was not tested.
