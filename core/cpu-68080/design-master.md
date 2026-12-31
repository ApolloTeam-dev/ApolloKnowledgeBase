---
title: 68080 Design Master, the leading design principles
type: reference
owner: WDrijver
status: reviewed
origin: human
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, design, architecture, registers, ammx, mac, fpu, memory, overview]
related:
  - core/cpu-68080/core-at-a-glance.md
  - core/cpu-68080/execution-units.md
  - core/cpu-68080/caches-and-memory.md
  - core/cpu-68080/bank-prefix.md
  - core/cpu-68080/prm/integer/mac.md
sources:
  - "Gunnar (core developer), Apollo 68080 Design Master sheet, relayed by WDrijver, 2026-12-18"
---

## Summary

Source: Gunnar. The Apollo 68080 Design Master states the leading principles
of the 68080 architecture: the goals the core is designed towards. It is a
design statement, not a description of one core: where a released core does
not have a feature yet, the table under "Where Core 13083 stands" says so.

## Details

### The sheet (G, 2026-12-18)

Source: Gunnar, as received. Only the layout is adapted to Markdown.

**Design goal for 68080:**

- High end Super Scalar 68080 CPU
- Powerful CISC instruction set, with 3 pipes and 6 instructions per cycle
- DSP/MAC instruction set for MP3 /Audio
- 128 bit AMMX instruction set for graphic, videos, for games, and OS GUI
  drawing
- Address calculation units and 3 full integer ALU execution units for
  highest performance of all general purpose code
- 64bit FPU for all FPU code

**Maximum memory performance is achieved by the combination of:**

- 68080 memory controller
- 68080 memory stream pre-fetcher
- 68080 data cache
- 68080 AMMX unit (The AMMX instruction set is perfect for 2D games)

**The 68080 architecture has:**

- Address register for pointers 16 regs
- Data register for math and logical calculations and for counters 32 regs
- FPU register for floating point 32 regs
- AMMX vector registers 32 regs

**The 68080 register naming convention is:**

- A0-A15 (32bit)
- D0-D31 (32bit)
- FP0-FP31 (64bit)
- V0-V31 (128bit)

### Where Core 13083 stands

| Design goal | State | See |
|---|---|---|
| 3 pipes, 6 instructions per cycle | 2 or 3 decoders are enabled, depending on the core (G). 6 is the peak with fused pairs | [execution-units.md](execution-units.md) |
| DSP/MAC for MP3 and audio | Implemented | [prm/integer/mac.md](prm/integer/mac.md) |
| 128-bit AMMX | Implemented. Use only the 128-bit forms | [prm/ammx/ammx-format.md](prm/ammx/ammx-format.md) |
| 64-bit FPU, FP0-FP31 | Implemented, with a new encoding | [prm/fpu-unit.md](prm/fpu-unit.md) |
| D0-D31 | Implemented for every integer instruction | [bank-prefix.md](bank-prefix.md) |
| A0-A15 | A8-A15 only in a few instructions; don't use them in programs yet (G) | [prm/programming-model.md](prm/programming-model.md) |
| Memory controller, prefetcher, data cache | Implemented | [caches-and-memory.md](caches-and-memory.md) |

## Differences from AmigaOS / AROS / 68060

- The 68060 has 8 data, 8 address and 8 FPU registers. The 68080 has 32 data
  registers, 16 address registers, 32 FPU registers and 32 AMMX vector
  registers.
- The 68060 has no MAC and no SIMD unit. On the 68080, MAC is meant for
  audio work and AMMX for graphics, video, games and GUI drawing.
- The 68060 FPU works in 80-bit extended precision. The 68080 FPU is 64-bit.
- Memory speed on the 68080 comes from the memory controller, the stream
  prefetcher, the data cache and AMMX working together, not from the cache
  alone.

## Do / Don't

- DO keep counters, math and logic in data registers (D0-D31) and pointers
  in address registers (A0-A15): that is the split the design is built on.
- DO use AMMX for graphics, video, 2D games and GUI drawing, and MAC for
  audio.
- DON'T read the sheet as a feature list of one core: check the table above
  and the decoder map for what a core runs today.
