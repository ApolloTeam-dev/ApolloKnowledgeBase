---
title: P21 serial debug header (UART)
type: reference
owner: WDrijver
status: reviewed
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
  - "WDrijver (maintainer), 2026-12-26: TX and RX are the cable's names, 3.3 V signal level, no GND wire"
---

## Summary

The V4 Standalone and the V4 UniCorn have their serial port (UART) on the
10-pin header **P21**, for debug output to another computer through a USB TTL
serial cable. The two boards use **different pins**, and the pins are named
from the **cable's** side: connect TX to TX and RX to RX.

## Details

![P21 serial debug pinout of the V4 Standalone and the V4 UniCorn](images/p21-serial-debug.svg)

| Pin label | Connect to | V4 Standalone | V4 UniCorn (A6000) |
|---|---|---|---|
| UART-TX | TX of the cable (the V4 receives) | Pin 6 | Pin 7 |
| UART-RX | RX of the cable (the V4 sends) | Pin 10 | Pin 9 |
| NC | Nothing (not connected) | 1-5, 7, 8, 9 | 1-6, 8, 10 |

- **Layout:** even pins 2-10 on the top row, odd pins 1-9 on the bottom
  row, key notch under pin 5.
- **Direction:** the labels are the cable's, not the V4's (WDrijver,
  2026-12-26). Debug output of the V4 comes out of the UART-RX pin.
- **Cable:** a USB TTL serial cable with a 3.3 V signal level (WDrijver,
  2026-12-26).
- **Ground:** P21 has no GND pin; only TX and RX are connected (WDrijver,
  2026-12-26).
- **Terminal:** 115200 baud, 8 data bits, no parity, 1 stop bit.
- **Other boards:** on the V4 IceDrake, P21 is not a serial port but the USB
  header for mouse and joypad, with 5 V on pins 1 and 2.
- **Not in the knowledge base yet:** where the V4 Firebird, Manticore and
  IceDrake have their serial port.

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
- DO connect TX to TX and RX to RX. Don't cross them, as you would between
  two devices that each name their own output TX.
- DON'T connect the cable's supply wire (VCC): only TX and RX are used.
- DON'T connect a serial cable to P21 on a V4 IceDrake: that header carries
  5 V for USB.
- DON'T connect an RS-232 cable or a cable with 5 V signals to P21.
