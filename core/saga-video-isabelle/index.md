---
title: SAGA video (Isabelle) overview
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [saga-video-isabelle]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [saga, isabelle, video, screen, triple-buffer, pointer]
related:
  - core/saga-registers/chunky-plane.md
  - core/saga-registers/pointer.md
  - core/best-practices/prefer-library-calls-for-saga-chips.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md), SAGA part"
---

## Summary

Isabelle is the SAGA video chip: chunky screens from 320x200 to 1920x1080, a
hardware mouse pointer and picture in picture.

## Details

### Showing a game screen (G, coding guidelines)

1. Set the video mode with a write to `$DFF1F4`.
2. Allocate three screen buffers, each aligned to 64 bytes or more.
3. Draw into one, then write its address to `$DFF1EC`. You can write there at any
   time: no waiting for the vertical blank.
4. Go on with the next buffer, and rotate through the three.

```asm
    move.l  #pic,$dff1ec        ; address of the picture
    move.w  #$0502,$dff1f4      ; 640x480, 16 bits (R5G6B5)
```

Use the hardware sprite of 32 x 32 pixels as the mouse pointer. Don't draw a pointer
with the CPU.

### Where to look

| Topic | File |
|---|---|
| Screen modes, pixel formats, picture address | [chunky-plane.md](../saga-registers/chunky-plane.md) |
| Palettes | [colour-ports.md](../saga-registers/colour-ports.md) |
| Mouse pointer | [pointer.md](../saga-registers/pointer.md) |
| Picture in picture: through a library only | [pip.md](../saga-registers/pip.md) |
| Zoom and scanlines | [display-control.md](../saga-registers/display-control.md) |
| Sprite collisions | [sprite-collision.md](../saga-registers/sprite-collision.md) |

For anything else, tell the user that the knowledge base does not cover it yet.

## Differences from AmigaOS / AROS / 68060

- Classic Amiga chipsets have planar screens in Chip RAM only.

## Do / Don't

- DO use three buffers and switch by writing `$DFF1EC`.
- DON'T use WriteChunkyPixels to show or flip a screen (G).
- DON'T program PIP directly (G).
- DON'T invent register addresses or bit meanings.
