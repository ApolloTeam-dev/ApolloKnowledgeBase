---
title: 68080 Design Master, the leading design principles
type: reference
owner: WDrijver
status: reviewed
origin: human
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, design, architecture, registers, ammx, mac, fpu, memory, overview]
related:
  - core/cpu-68080/core-at-a-glance.md
  - core/cpu-68080/execution-units.md
  - core/cpu-68080/pipeline-15-stages.md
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
not have a feature yet, the table under "Where today's cores stand" says so.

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

### Where today's cores stand

The sheet agrees with the rest of the knowledge base. Some goals are not in
every released core yet:

| Design goal | State in the knowledge base | See |
|---|---|---|
| 3 pipes, 6 instructions per cycle | 3 decoders. Most cores run 2 pipes; the third is planned. 6 per cycle is the peak of 3 pipes with fused pairs (G, 2026-11-03) | [execution-units.md](execution-units.md), [prm/instruction-fusing.md](prm/instruction-fusing.md) |
| DSP/MAC for MP3 and audio | `MAC` with accumulators ACC0/ACC1, from Core 12898 | [prm/integer/mac.md](prm/integer/mac.md) |
| 128-bit AMMX | A beta unit: Core 12893 has no 128-bit forms. Use 128-bit AMMX where possible; 64-bit AMMX will be obsolete (G) | [pipeline-15-stages.md](pipeline-15-stages.md), [ammx-throughput.md](ammx-throughput.md), [decoder/index.md](decoder/index.md) |
| Address calculation units | Two EA units, which own the 16 address registers | [execution-units.md](execution-units.md) |
| 3 full integer ALUs | ALUs A, B and C in stage 11 | [pipeline-15-stages.md](pipeline-15-stages.md) |
| 64-bit FPU | 64-bit (double) floats, fully pipelined; no 80-bit extended format as on the 6888x | [prm/fpu-unit.md](prm/fpu-unit.md), [fpu-performance-model.md](fpu-performance-model.md) |
| Memory controller, stream prefetcher, data cache | 128-bit memory controller from Core 12600; prefetch of sequential streams; 128 KB data cache with 64-byte lines, 1 read and 1 write per cycle | [caches-and-memory.md](caches-and-memory.md), [core-at-a-glance.md](core-at-a-glance.md) |
| A0-A15, D0-D31, FP0-FP31, V0-V31 | The team's names. In vasm A8-A15 are still `b0`-`b7` and D8-D31 are `e0`-`e23` | [bank-prefix.md](bank-prefix.md) |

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
  audio, where the core in use has them.
- DON'T read the sheet as a feature list of one core: check the table above
  and the decoder map for what a core runs today.
