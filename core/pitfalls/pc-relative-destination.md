---
title: PC-relative destinations are miscomputed after a full-extension source
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [official]
components: [cpu-68080, toolchain]
applies_to:
  core: "any"
  os: [any]
tags: [68080, pc-relative, addressing, memory-corruption, vasm]
related:
  - core/cpu-68080/prm/integer-unit.md
  - toolchain/vasm-assembler.md
  - toolchain/pitfalls/vasm-pc-relative-destination.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rule 22), 7.2 and 9.4"
---

**Not confirmed for Core 13012**: from the manual only.

## Symptom

Silent memory corruption: a write meant for a variable lands somewhere else.
It happens in instructions that combine an extended-format source with a
PC-relative destination.

## Cause

The 68080 allows PC-relative addressing for destinations (the 68000–68060
only for sources). The PC used is the address of the destination's extension
word, and it is computed wrongly when the source uses the full extension
format, for example `(table.l,d0.w)` or memory indirect (official: "not
calculated correctly with some extended source formats").

## Wrong

```asm
    move.b  (table.l,d0.w),result(pc)   ; destination miscomputed
```

## Right

Address the destination through a register:

```asm
    lea     result(pc),a1
    move.b  (table.l,d0.w),(a1)
```

## Detection

Scan the assembler listing for MOVE (and the other instructions above) with
destination mode 7/2 (`d16(pc)`) and a full-format source.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| PC-relative destination is not calculated correctly with some extended source formats | (official) PRM, integer unit page | any | Manual |
