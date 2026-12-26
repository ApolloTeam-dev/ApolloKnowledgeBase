---
title: P21 serial debug header (UART)
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [official]
components: [hardware]
applies_to:
  core: "any"
  os: [any]
  board: [v4-standalone, v4-unicorn]
tags: [hardware, header, serial, uart, debug, ttl, pinout, p21]
related:
  - hardware/index.md
  - hardware/v4-generic/p22-secondary-sd-slot.md
  - toolchain/apollolib/debug.md
  - guides/testing-on-v4-hardware.md
sources:
  - "Apollo diagram \"Apollo V4 - Serial Output (Debugging Tool)\" (WDrijver, maintainer, 2026-12-26)"
---

## Summary

The V4 Standalone and the V4 UniCorn have their serial port (UART) on the
10-pin header **P21**, for debug output to another computer through a USB TTL
serial cable. The two boards use **different pins**.

## Details

![P21 serial debug pinout of the V4 Standalone and the V4 UniCorn](images/p21-serial-debug.svg)

| Signal | Function | V4 Standalone | V4 UniCorn (A6000) |
|---|---|---|---|
| UART-TX | Serial transmit | Pin 6 | Pin 7 |
| UART-RX | Serial receive | Pin 10 | Pin 9 |
| NC | Not connected | 1-5, 7, 8, 9 | 1-6, 8, 10 |

- **Layout:** even pins 2-10 on the top row, odd pins 1-9 on the bottom
  row, key notch under pin 5.
- **Cable:** a USB TTL serial cable.
- **Terminal:** 115200 baud, 8 data bits, no parity, 1 stop bit.
- **Other boards:** on the V4 IceDrake, P21 is not a serial port but the USB
  header for mouse and joypad, with 5 V on pins 1 and 2.
- **Not in the diagram:** where to connect the cable's ground, the signal
  voltage, whether TX and RX are named from the V4's side or the cable's,
  and where the V4 Firebird, Manticore and IceDrake have their serial port.

## Differences from AmigaOS / AROS / 68060

- A classic Amiga has its serial port on a DB25 connector with RS-232
  levels. P21 is for a TTL cable. Software uses the same Paula registers
  (`SERPER`, `SERDATR`, `SERDAT`), see
  [ApolloLib serial debug output](../../toolchain/apollolib/debug.md).
- The Apollo accelerators have no such header: use the Amiga's own serial
  port.

## Do / Don't

- DO check the board model first: the Standalone and the UniCorn use
  different pins.
- DON'T connect a serial cable to P21 on a V4 IceDrake: that header carries
  5 V for USB.
- DON'T connect an RS-232 cable to P21.
