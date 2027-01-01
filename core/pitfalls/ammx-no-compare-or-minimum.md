---
title: AMMX has no compare, minimum or maximum
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured]
measured_on: "Core 13083"
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 13083"
tags: [68080, ammx, simd, compare, minimum, maximum, vasm]
related:
  - core/cpu-68080/prm/ammx/ammx-format.md
  - core/cpu-68080/prm/ammx/vsub.md
  - core/cpu-68080/prm/ammx/vadd.md
sources:
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods (core/cpu-68080/decoder/ammx.md)"
  - "Result tests on a V4 UniCorn, core 13083, 64 values per opcode, 2026-12-31"
---

## Symptom

Code with an AMMX compare, minimum or maximum gives wrong pixels. It doesn't crash:
there is no trap, and an older assembler accepts the 64-bit names.

## Cause

The decoder sheet has no such instructions (G). The core still runs their old opcodes:
`$69`-`$6F` and `$72`-`$77` in word 2 bits 7-0 give `b OR (ea)` (M).
The old 64-bit forms that vasm wrote before 2027-01-01, such as `pminub`, don't do what their name says
either (M).

## Wrong

```text
    pminub  d0,d1,d2         ; accepted by an older vasm, but no minimum
```

## Right

Use the saturating subtract and add. For 16 unsigned bytes in v0 and v1, with the
result in v2:

```asm
; minimum: v1 - max(0, v1 - v0)
    dc.w    $FE00,$1256      ; vsubus.b v0,v1,v2
    dc.w    $FE02,$1252      ; vsub.b   v2,v1,v2

; maximum: v0 + max(0, v1 - v0)
    dc.w    $FE00,$1256      ; vsubus.b v0,v1,v2
    dc.w    $FE00,$2250      ; vadd.b   v0,v2,v2
```

## Detection

Search for `pmin`, `pmax`, `pcmp`, `vmin`, `vmax` and `vcmp` in sources. Test every AMMX
instruction with known data: that the assembler accepts it proves nothing.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| No compare, minimum or maximum | (G) decoder sheet | Core 13083 | |
| What the old opcodes do | (M) | Core 13083 | each opcode on 64 pairs of 16 bytes, compared with exact models |
| The formulas | (M) | Core 13083 | VSUBUS.B, VSUB.B and VADD.B on 64 pairs each; the formulas for all pairs of bytes on the PC |
