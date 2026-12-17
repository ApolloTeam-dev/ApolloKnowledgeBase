---
title: AMMX instruction throughput measured on Core 12893
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured]
measured_on: "Core 12893"
components: [cpu-68080]
applies_to:
  core: "Core 12893"
  os: [any]
tags: [68080, ammx, throughput, latency, pmul, paddw, e-registers, timing]
related:
  - core/cpu-68080/prm/ammx-unit.md
  - core/best-practices/interleave-dependency-chains.md
  - core/pitfalls/ammx-separate-load-and-store.md
sources:
  - "ApolloOS-Port test/tools/AmmxOps.c with the snippets in test/ammxops/*.s (encoded by vasm 2.0g -m68080 through tools/ammxinline.py), V4 Unicorn, Core 12893, ApolloOS R9.9-RC04, two runs, 2026-12-06"
---

## Summary

On Core 12893, 26 kinds of 64-bit AMMX instruction run at the same rate
(M): register, immediate and memory sources, D and E registers, loads,
stores, packs and transposes, and dependent chains of PADDW and PMUL88 as
fast as independent ones. In a loop of 8 AMMX instructions and 4 integer
instructions, a pass takes 11 cycles (13 in some runs), so an AMMX
instruction costs at most 1.375 cycles there, the loop's share included.

## Details

### Method (M)

`C:AmmxOps`: per kind, a loop of 8 instructions of that kind, then
`ADDQ.L #1,A0`, `SUBQ.L #1,A2`, `CMPA.W #0,A2`, `BNE.S`; 2048 passes; the
68080 clock counter (`MOVEC CCC`); best of 9; D-cache warm. "dep" means each
instruction uses the result of the one before.

### Results on Core 12893 (M)

| Kind | Example instruction (first of the 8) | Cycles per pass, run 1 / run 2 |
|---|---|---|
| PADDW, register | `PADDW D1,D1,D1` | 11 / 13 |
| PADDW, dependent chain | 8 x `PADDW D1,D1,D1` | 11 / 11 |
| PADDW.W, immediate | `PADDW.W #16,D1,D1` | 11 / 11 |
| PADDW, E registers | `PADDW E1,E1,E1` | 13 / 11 |
| PADDW, E source to D, D source to E | `PADDW E0,D1,D1`, `PADDW D1,E1,E1` | 11-13 |
| PADDW, E8 into E1-E7 | `PADDW E8,E1,E1` | 13 / 11 |
| PADDW, E registers, dependent chain | 8 x `PADDW E8,E1,E1` | 11 / 11 |
| PMUL88, register | `PMUL88 D0,D1,D1` | 11 / 11 |
| PMUL88.W, immediate | `PMUL88.W #362,D1,D1` | 11 / 11 |
| PMUL88, dependent chain (D and E) | 8 x `PMUL88 D0,D1,D1` | 11 / 11 |
| PMULL, memory source | `PMULL 0(A1),D1,D1` | 13 / 11 |
| PMULL, E registers | `PMULL E8,E1,E1` | 11 / 11 |
| PMAXSW, E registers | `PMAXSW E8,E1,E1` | 11 / 13 |
| LOAD.Q `d16(An)` into D / E | `LOAD.Q 0(A1),D1` | 11 / 11-13 |
| STORE `d16(An)` | `STORE D1,0(A1)` | 11 / 11 |
| PACKUSWB to memory | `PACKUSWB D1,D2,0(A1)` | 11 / 11 |
| TRANSHI / TRANSLO | `TRANSHI D0-D3,D4:D5` | 11 / 13 |
| PMUL88 followed by PADDW using its result 1 or 4 instructions later | `PMUL88 E8,E1,E1` / `PADDW E1,E5,E5` | 11-13 |

The 11 or 13 cycles per pass vary between runs for every kind alike, not
with the kind.

TRANSHI / TRANSLO are discontinued: Gunnar (G, 2026-12-17) marks them in the
decoder sheet as forms that will be dropped from the instruction set
([decoder/ammx.md](decoder/ammx.md)). Don't use them in new code.

### What the numbers show

- No AMMX kind measured here is slower than another: a multiply, a
  memory source, a transpose and an add cost the same.
- A dependent chain of PADDW or PMUL88 runs as fast as independent
  instructions: at this rate no result latency shows.
- E registers cost the same as D registers.

### Not measured

- The cost of one AMMX instruction without the loop: the 4 integer
  instructions of the loop and their pairing with AMMX are not separated.
- 128-bit AMMX: Core 12893 has no 128-bit forms.
- Unaligned stores, and the memory bandwidth limit of long runs (the
  snippets touch at most 64 bytes).

## Differences from AmigaOS / AROS / 68060

- The 68000-68060 have no AMMX.
- On Core 12893 the AMMX multiply forms measured here take no more cycles
  than an add.

## Do / Don't

- DON'T expect a gain from reordering AMMX code to hide a multiply
  latency in loops like these: on Core 12893 none shows (M).
- DO prefer fewer AMMX instructions over cheaper kinds: every kind measured
  costs the same.
- DO use E registers freely for AMMX work: they cost the same as D
  registers (M).
