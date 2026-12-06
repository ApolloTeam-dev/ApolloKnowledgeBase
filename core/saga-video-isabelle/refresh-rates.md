---
title: SAGA refresh rates of every resolution, measured on Core 12893
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, official, other]
measured_on: "Core 12893"
components: [saga-video-isabelle]
applies_to:
  core: "Core 12893"
  os: [any]
tags: [saga, video, vertb, vertical-blank, refresh-rate, screen-mode, frame-rate, timing, read-back]
related:
  - core/saga-registers/chunky-plane.md
  - core/saga-video-isabelle/index.md
  - core/cpu-68080/performance-counters.md
sources:
  - "ApolloOS-Port test/tools/SagaProbe.c (ad427634), V4 Unicorn, Core 12893, ApolloOS R9.9-RC04, 2026-12-06"
  - "core/saga-registers/chunky-plane.md (official): GFXMODE, the resolution table, the read-back copies at $DFE000-$DFE1FF"
  - "Flype44, AMMX and 68080 notes from his V4 work (hypotheses on the VERTB rates of three SAGA modes and on user-mode reads, re-measured here), 2026-11/12"
---

## Summary

The vertical blank interrupt (VERTB) follows the SAGA resolution, and many
resolutions are not 50 or 60 Hz: 1920x1080 refreshes at 24.019 Hz,
800x600 at 60.100 Hz, 320x240 at 59.328 Hz (M). Code paced by VERTB runs at
the rate of the mode on screen.

## Details

### Method (M)

`SagaProbe` (ApolloOS-Port) opens a screen in each SAGA resolution (the
8-bit CLUT mode, mode ID `$10000r03` with the resolution index r in bits
8-15), lets it settle for 1 second, and counts VERTB interrupts with an
interrupt server (`AddIntServer(INTB_VERTB)`) that stamps the 68080 clock
counter (CCC). The CCC frequency is measured against timer.device's EClock
over the same interval: 99.313 MHz. Rate = intervals x CCC frequency / CCC
span of 150 intervals.

### VERTB rate per resolution (M)

| Mode ID | Resolution | VERTB rate |
|---|---|---|
| `$10000003` | 320x200 | 59.328 Hz |
| `$10000103` | 320x240 | 59.328 Hz |
| `$10000203` | 320x256 | 59.830 Hz |
| `$10000303` | 640x400 | 59.328 Hz |
| `$10000403` | 640x480 | 60.012 Hz |
| `$10000503` | 640x512 | 49.851 Hz |
| `$10000603` | 960x540 | 59.979 Hz |
| `$10000703` | 480x270 | 59.979 Hz |
| `$10000803` | 304x224 | 60.012 Hz |
| `$10000903` | 1280x720 | 49.999 Hz |
| `$10000A03` | 640x360 | 49.999 Hz |
| `$10000B03` | 800x600 | 60.100 Hz |
| `$10000C03` | 1024x768 | 60.101 Hz |
| `$10000D03` | 720x576 | 49.851 Hz |
| `$10000E03` | 848x480 | 59.979 Hz |
| `$10000F03` | 640x200 | 59.328 Hz |
| `$10001003` | 1920x1080 | 24.019 Hz |
| `$10001103` | 1280x800 | 59.951 Hz |
| `$10001203` | 1280x1024 | 50.084 Hz |
| `$10001303` | 1440x900 | 50.001 Hz |

The resolution index is the same field as in GFXMODE
([chunky-plane.md](../saga-registers/chunky-plane.md)); the colour format
(8-bit CLUT here) is not expected to change the timing, but only the CLUT
modes were measured.

### Reads in user mode (M)

- `$DFF204` reads `$0000` in user mode (three reads).
- The read-back copy of the chunky pointer, `$DFE1EC`, reads as a long and
  as two words with the same value (`$25FE3F20` = `$25FE`, `$3F20`). The
  read-back area itself is documented in
  [chunky-plane.md](../saga-registers/chunky-plane.md).

## Differences from AmigaOS / AROS / 68060

- On a classic Amiga VERTB is 50 Hz (PAL) or 60 Hz (NTSC). On the V4 it
  follows the SAGA mode on screen: a program that counts VERTB as 50 per
  second runs at the wrong speed in most SAGA resolutions, and at half
  speed or less in 1920x1080.

## Do / Don't

- DO measure time with the CCC counter or timer.device, not by counting
  VERTB, when the screen may be a SAGA resolution.
- DO pace animation by VERTB when it must follow the display, and expect
  the rate of the table above for the mode in use.
- DON'T assume 50 or 60 Hz for a SAGA screen.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| VERTB rate of each of the 20 resolutions | (M) | Core 12893 | SagaProbe: VERTB server stamping CCC, CCC calibrated against the EClock |
| `$DFF204` reads 0 in user mode | (M) | Core 12893 | SagaProbe |
| `$DFE1EC` readable as a long and as words | (M) | Core 12893 | SagaProbe |
