---
title: USB and DB9 input devices share the classic port registers
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code]
measured_on: "Core 12900"
components: [general, hardware]
applies_to:
  core: "Core 12900"
  os: [any]
tags: [saga, input, joystick, joypad, mouse, usb, db9, wheel]
related:
  - core/saga-registers/input.md
  - toolchain/apollolib/input.md
sources:
  - "Test on a V4 UniCorn, Core 12900, 2026-12-22: registers polled every 20 ms while real devices were moved"
  - "ApolloOS R10 ApolloControllerTest, sys/Tools/ApolloControllerTest/input.c"
---

**Not confirmed for Core 13062**: measured on an earlier core.

## Symptom

- Code that reads `$DFF20A`/`$DFF20C` to see only the DB9 ports gets 0.
- A program that wants to tell a USB mouse from a DB9 mouse cannot.
- A joystick in port 0 seems to give odd or stuck directions when
  `$DFF00A` is decoded in the classic way.
- A press on the USB joypad also looks like a press on the joystick in
  port 1.

## Cause

On Core 12900 (M):

- `$DFF20A` and `$DFF20C`, documented as the "vanilla" DB9 ports, stayed 0
  for every device.
- A USB mouse and a DB9 mouse in port 0 move the same counters in
  `$DFF00A` and use the same button bits: `$BFE001` bit 6 (left),
  `$DFF016` bit 10 (right). Only the USB mouse has the wheel counter
  `$DFF212`.
- Port 0 is always counted like a mouse. A joystick there moves the
  counters away from their resting place, and back when it is released:

| Switch | Change in `$DFF00A` | Classic value in `$DFF00C` (port 1) |
|---|---|---|
| Up | high byte +1 | `$0100` |
| Left | high byte −1 | `$0300` |
| Down | low byte +1 | `$0001` |
| Right | low byte −1 | `$0003` |

- The USB joypad in `$DFF220` also drives port 1: its cross pad gives the
  classic directions in `$DFF00C`, A is fire (`$BFE001` bit 7), B is
  `$DFF016` bit 14, Start is `$DFF016` bit 12.
- On the tested Apollo USB joypad the left stick sends the same bits as the
  cross pad, and the right stick the same bits as A, B, X and Y.

## Wrong

```c
UWORD v = *(volatile UWORD *)0xDFF20A;  /* always 0 on Core 12900 */
BOOL right = (v & 0x0002) != 0;
```

## Right

DO read a joystick in port 1 from `$DFF00C`. DO leave out what
`$DFF220` reports at the same time if the two must be told apart.

DO decode a joystick in port 0 from the distance to the resting place,
modulo 4. That is the classic value again:

```c
UWORD v = *(volatile UWORD *)0xDFF00A;
UWORD dx = (UBYTE)(v - rest) & 3;               /* rest: $DFF00A, stick released */
UWORD dy = (UBYTE)((v >> 8) - (rest >> 8)) & 3;
UWORD classic = dy << 8 | dx;                   /* decode as JOYxDAT */
```

DO take a new `rest` when a mouse has moved the counters: a joystick alone
never moves them by more than 2.

DO let the user choose when a program must show or configure one mouse of
the two. DO treat a rising `$DFF212` counter as "wheel up" (away from the
user).

## Detection

Look for reads of `$DFF20A` and `$DFF20C`, and for JOY0DAT decoded as a
joystick without a resting place.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| `$DFF20A`/`$DFF20C` stay 0 | (M) | Core 12900 | Polled every 20 ms in 12 steps: USB mouse, DB9 mouse, joystick in both ports, USB joypad |
| USB and DB9 mouse share counters and buttons | (M) | Core 12900 | Same test: both change only `$DFF00A`, `$BFE001` bit 6 and `$DFF016` bit 10 |
| Joystick in port 0 moves the counters by 1 and back | (M) | Core 12900 | Rest `$8034`: up `$8134`, down `$8035`, left `$7F34`, right `$8033` |
| Two switches together give a distance of 2 | (SRC) | Core 12900 | Follows from the modulo 4 rule; the decoder in ApolloControllerTest uses it, passed a hand test |
| The joypad in `$DFF220` drives port 1 | (M) | Core 12900 | `$DFF220` and `$DFF00C`, `$BFE001`, `$DFF016` change together |
| A rising wheel counter is "up" | (M) | Core 12900 | Hand test with the Apollo USB mouse in ApolloControllerTest |
