---
title: 68080 FPU precision and rounding differ from the 6888x
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, fpu, precision, rounding, fdiv, fsqrt, transcendental]
related:
  - core/cpu-68080/prm/fpu-unit.md
  - core/pitfalls/fpu-float-to-integer-conversion.md
  - core/pitfalls/fpu-broken-instructions.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 4.2"
  - "Gunnar (core developer), FPU precision targets, 2026-10-30"
---

## Symptom

Floating-point results differ from a 68881/68882 or from C on another
platform: `fdiv` and `fsqrt` are less precise than a double.

## Cause

Precision is a design choice (G, 2026-10-30): most games need 23 bits, and
more precision costs cycles and FPGA space. The targets are full 64 bits on
`fmul` and `fadd`, and about 40 bits on `fsqrt` and `fdiv`.

Older V4 cores use 11 nibbles of fraction; V2 core 2.17 about 8 (official).

## Wrong

```asm
    fmove.d #2.0,fp0
    fsqrt.x fp0             ; assumes 53 correct bits
```

## Right

- Add a Newton step after `fsqrt`/`fdiv` when you need more than about 40
  bits.
- Discuss precision requirements with the Apollo team (G).

## Detection

Compare results with a reference implementation on the full input range, in
ulp. Check code that relies on exact rounding (interval arithmetic, financial
code, bit-exact codecs).

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Precision targets: 64 bits on fmul/fadd, about 40 on fsqrt/fdiv | (G, 2026-10-30) | Core 12841 | Statement |
| Older V4 cores 11 nibbles fraction, V2 2.17 about 8 | (official) PRM, FPU unit page | Older cores | Manual |
