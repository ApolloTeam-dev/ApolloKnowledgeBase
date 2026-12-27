---
title: "68080 core at a glance: registers, clock, caches, detection"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, source-code]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, registers, caches, clock, attnflags, overview]
related:
  - core/cpu-68080/design-master.md
  - core/cpu-68080/execution-units.md
  - core/cpu-68080/caches-and-memory.md
  - core/cpu-68080/prm/programming-model.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "Gunnar (core developer), addition to the coding guidelines: Coding style, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods (core/cpu-68080/decoder/index.md)"
  - "ApolloOS R10 source, rom/graphics/disp_saga.c and rom/processor/processor_init.c, 2026-12-27"
---

## Summary

The key facts of the 68080 on one page, with links to the details.

## Details

| Item | Value |
|---|---|
| Registers | A0-A7 and D0-D31 (32 bits), FP0-FP31 (64 bits), V0-V31 (128 bits) (G, 2026-12-26). A8-A15 exist, but programs don't use them yet: [programming-model.md](prm/programming-model.md) |
| Instruction groups | 1 to 6 instructions, at most 16 bytes, per cycle (G): [execution-units.md](execution-units.md) |
| Decoders | 2 or 3 enabled, depending on the core (G) |
| Pipeline | About 10 stages (G) |
| Cache lines | 64 bytes, instruction and data cache (G): [caches-and-memory.md](caches-and-memory.md) |
| Data cache | 1 read (up to 16 bytes) and 1 write per cycle, write-through (G) |
| Alignment | Not needed, by any instruction (G) |
| FPU | About 6 cycles latency for FADD and FMUL (G): [fpu-performance-model.md](fpu-performance-model.md) |
| Clock | 7.09379 MHz times the multiplier in the low byte of `$DFF3FC` (SRC): x14 is 99.3 MHz |
| Detection | Bit 10 of `SysBase->AttnFlags` (SRC) |
| Core number | `$DFF3EA` (SRC): [system.md](../saga-registers/system.md) |

Sizes of the caches are not stated by the core developer, so they are not listed.

## Differences from AmigaOS / AROS / 68060

- The 68040 and 68060 have cache lines of 16 bytes.
- AmigaOS does not define AttnFlags bit 10.

## Do / Don't

- DO test AttnFlags bit 10 before you run 68080 code in a program that can start
  on another CPU.
- DON'T assume a number of pipes: a core has 2 or 3 decoders enabled.
