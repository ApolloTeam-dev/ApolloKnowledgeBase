---
title: 68080 FPU precision and rounding differ from the 6888x
type: pitfall
owner: TuKo1982
status: draft
origin: ai-assisted
basis: [core-developer, measured]
measured_on: "Core 12991"
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, fpu, precision, rounding, fdiv, fsqrt, transcendental]
related:
  - core/cpu-68080/prm/fpu-unit.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), section 4.2"
  - "Gunnar (core developer), FPU precision targets, 2026-10-30"
  - "Hardware test tools/v4/tests/fpu-new-forms on a V4 UniCorn"
---

## Symptom

Floating-point results differ from a 68881/68882 or from C on another
platform: `fdiv` and `fsqrt` are less precise than a double.

## Cause

Precision is a design choice (G, 2026-10-30): most games need 23 bits, and
more precision costs cycles and FPGA space. The targets are full 64 bits on
`fmul` and `fadd`, and about 40 bits on `fsqrt` and `fdiv`.

Measured on Core 12991 (M), the largest relative error of three values each:

| Operation | Error | Example |
|---|---|---|
| FMUL | none found | 0.1 x 0.1 exact to the last bit |
| FADD | last bit | 0.1 + 0.2 = $3FD3333333333333, IEEE gives ...34 |
| FDIV | 2^-40 | 1 / 3 = $3FD5555555555000 |
| FSQRT | 2^-33 | square root of 3 = $3FFBB67AE8500000 |
| FSIN, FCOS, FTAN, FATAN, FETOX, FLOGN of 0.5 | 2^-31 to 2^-40 | |

## Wrong

```asm
    fmove.d #2.0,fp0
    fsqrt.x fp0             ; assumes 53 correct bits
```

## Right

- Add a Newton step after FDIV when you need more than about 40 bits, and
  after FSQRT when you need more than about 33.
- Discuss precision requirements with the Apollo team (G).

## Detection

Compare results with a reference implementation on the full input range, in
ulp. Check code that relies on exact rounding (interval arithmetic, financial
code, bit-exact codecs).

## Evidence

| Claim | Source | Method |
|---|---|---|
| Precision is a design choice, targets of 64 and about 40 bits | (G, 2026-10-30) | Statement |
| Errors in the table | (M, Core 12991) | `tools/v4/tests/fpu-new-forms`, V4 UniCorn: results compared with exact values |
