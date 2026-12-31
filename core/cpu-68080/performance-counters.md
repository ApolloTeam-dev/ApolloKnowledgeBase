---
title: "68080 cycle counter: timing code with movec ccc"
type: reference
owner: TuKo1982
status: draft
origin: ai-assisted
basis: [official]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, counters, ccc, movec, benchmark, timing]
related:
  - core/cpu-68080/prm/integer/movec.md
sources:
  - "AKB test programs tools/v4/tests/fpu-m68881 and tools/v4/tests/akbtest.h (akb_ccc)"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update dec 2026)"
---

## Summary

The clock cycle counter CCC (`$809`) counts clock cycles and can be read in user mode
with `movec`.

## Details

```asm
    movec   ccc,a1          ; before
    ; ... the code to time ...
    movec   ccc,d0          ; after
    sub.l   a1,d0           ; cycles, including one MOVEC
```

- vasm takes the register by name only: `movec $809,d0` is an error.
- In GCC inline assembler write the words: `.short 0x4e7a,0x0809` is
  `movec ccc,d0`.
- The counter has 32 bits: it wraps after about 43 seconds at 99 MHz. Add up shorter
  pieces for longer runs.
- Measure under `Disable()` for a few thousand cycles at most, and repeat the
  measurement: the first pass fills the caches.

From the manual, not confirmed for Core 13083.

The manual also lists a counter for each pipe (IEP1 to IEP3) and the configuration
register PCR: see [movec.md](prm/integer/movec.md).

## Differences from AmigaOS / AROS / 68060

- The 68060 has no cycle counter, and `movec` is privileged there.

## Do / Don't

- DO throw away the first pass, and take the lowest of several runs.
- DON'T keep interrupts off for long measurements.
