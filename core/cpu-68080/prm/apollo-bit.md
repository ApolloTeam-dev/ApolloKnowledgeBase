---
title: "68080 Apollo bit (SR bit 11)"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [official]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, sr, multitasking]
related:
  - core/cpu-68080/prm/integer/move-sr.md
  - core/cpu-68080/bank-prefix.md
sources:
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update dec 2026)"
---

## Summary

SR bit 11, the Apollo bit, asks a patched AmigaOS ROM to save D8-D31 and A8-A15
of this program when it switches tasks. ApolloOS always saves them.

## Details

- `ori.w #$800,sr` sets the bit and `andi.w #$f7ff,sr` clears it. The 68080
  allows both in user mode. A change of any other SR bit in user mode still gives
  a privilege violation.
- The bit belongs to the program that sets it. It says nothing about other
  programs, so there is no need to clear it at the end.
- Not confirmed for Core 13083 (manual only).

## Differences from AmigaOS / AROS / 68060

- On the 68000-68060 every write to SR is privileged.
- ApolloOS saves all registers in every task switch, with or without the bit.

## Do / Don't

- DO set the bit in a program that uses D8-D31 and must also run on AmigaOS with
  an Apollo ROM patch.
- DON'T expect the bit of one program to protect another.
