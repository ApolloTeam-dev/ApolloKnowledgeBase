---
title: AMMX behaviour measured on Core 12893
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, official, other]
measured_on: "Core 12893"
components: [cpu-68080]
applies_to:
  core: "Core 12893"
  os: [any]
tags: [68080, ammx, storec, storem, vperm, c2p, minterm, pavgb, psubusb, paddusb, e-registers, d-registers, task-switch, apollo-bit]
related:
  - core/cpu-68080/prm/ammx-unit.md
  - core/cpu-68080/prm/ammx/storec.md
  - core/cpu-68080/prm/ammx/storem.md
  - core/cpu-68080/prm/ammx/vperm.md
  - core/cpu-68080/prm/ammx/c2p.md
  - core/cpu-68080/prm/ammx/minterm.md
  - core/cpu-68080/prm/ammx/pavgb.md
  - core/cpu-68080/prm/ammx/psub.md
  - core/cpu-68080/prm/ammx/padd.md
  - core/cpu-68080/prm/ammx/load.md
  - core/cpu-68080/prm/apollo-bit.md
  - core/pitfalls/bitfield-clobbers-upper-half-of-dn.md
  - core/cpu-68080/ammx-throughput.md
sources:
  - "ApolloOS-Port test/tools/AmmxSem.c with the probes in test/ammxsem (ad427634), V4 Unicorn, Core 12893, ApolloOS R9.9-RC04, 2026-12-06"
  - "ApolloOS-Port test/tools/ERegSwitch.c (ad427634), the same machine, 2026-12-06"
  - "Apollo 68080 Programmer's Reference Manual, AMMX pages (core/cpu-68080/prm/ammx/)"
  - "Flype44, AMMX and 68080 notes from his V4 work (hypotheses on STOREC, STOREM, VPERM, C2P, MINTERM, PAVGB and E registers, re-measured here), 2026-11/12"
---

## Summary

On Core 12893 the AMMX instructions tested here do what the PRM pages say,
with four facts the PRM does not give: STOREC with a count above 8 writes
8 bytes, VPERM also takes E registers, a 32-bit MOVE to a D register keeps
its upper 32 bits, and under ApolloOS E0-E23 survive task switches with or
without the Apollo bit (M).

## Details

### Method (M)

`AmmxSem` (ApolloOS-Port) runs each instruction on inputs loaded from
memory and stores the result: 536 inputs per instruction (500 random, 36
pairs of the edge bytes $00 $01 $7F $80 $FE $FF), compared with a model
built from the PRM page. The encodings are vasm 2.0g's.

### As the PRM pages say (M)

| Instruction | Model | Result |
|---|---|---|
| `PSUBUSB ea,b,d` | d = b - ea per byte, unsigned saturating ([psub.md](prm/ammx/psub.md)) | as the model |
| `PADDUSB ea,b,d` | d = b + ea per byte, saturating at $FF ([padd.md](prm/ammx/padd.md)) | as the model |
| `PAVGB 8(A0),b,d` | (a + b + 1) >> 1 per byte, memory operand ([pavgb.md](prm/ammx/pavgb.md)) | as the model |
| `VPERM #$08192A3B,a,b,d` | byte i = byte (nibble i) of a:b, nibble 0-7 from a, 8-F from b, byte 0 the most significant ([vperm.md](prm/ammx/vperm.md)) | as the model, D and E registers |
| `C2P ea,d` | result byte k gets bit 7-k of each source byte; source byte 0 goes to bit 7 ([c2p.md](prm/ammx/c2p.md)) | as the model |
| `MINTERM a0-a3,d` | function = the low byte of the fourth register; result bit = function bit (a<<2 \| b<<1 \| c) ([minterm.md](prm/ammx/minterm.md)); discontinued (G, 2026-12-17), don't use in new code | as the model |
| `STOREM b,d,(A1)` | byte i written when bit 7-i of d's low byte is set ([storem.md](prm/ammx/storem.md)) | as the model, all 512 masks; bits above 7 ignored |
| `LOAD.W #$1234,d` | the word repeated to a quad ([load.md](prm/ammx/load.md)) | `1234123412341234` |
| condition codes | not affected | CCR $1F and $00 unchanged by PADDUSB |

### Beyond the PRM pages (M)

- **STOREC count above 8:** counts 9 to 16 write 8 bytes; the count is
  clamped. Counts -8 to 0 write nothing; 1 to 8 write the first n bytes
  ([storec.md](prm/ammx/storec.md) documents 0-8 and negative counts).
- **VPERM with E registers:** `VPERM #$08192A3B,E0,E1,E2` gives the same
  result as with D registers, although [vperm.md](prm/ammx/vperm.md) says
  a, b and d must be data registers.
- **The upper half of a D register:** `LOAD.Q` into D2, then
  `MOVE.L #$11223344,D2`, then `STORE D2`: the upper 32 bits are still the
  loaded ones. A 32-bit integer write does not clear the AMMX upper half
  (compare [bitfield-clobbers-upper-half-of-dn.md](../pitfalls/bitfield-clobbers-upper-half-of-dn.md):
  bit-field instructions do change it).

### E registers across task switches, ApolloOS (M)

`ERegSwitch` (ApolloOS-Port): a second process at the same priority
writes its own pattern into E0-E23 again and again, while the main task
holds another pattern in E0-E23 and spins for about 2 seconds without
touching them. Under ApolloOS R10 (development build) on Core 12893 all 24
registers kept their value, with the main task's SR bit 11 clear and with
it set, while the other process ran more than 3.3 million rounds during
each spin. This agrees with [apollo-bit.md](prm/apollo-bit.md): ApolloOS
saves the E registers on every task switch. AmigaOS 3.x with
vampire.resource was not measured here.

## Differences from AmigaOS / AROS / 68060

- The 68000-68060 have no AMMX. In AMMX the D registers are 64 bits wide;
  integer code that writes 32 bits leaves the upper half as it was.
- On ApolloOS a program does not need the Apollo bit or any call to keep
  its E registers; on a ROM-patched AmigaOS it needs the Apollo bit
  ([apollo-bit.md](prm/apollo-bit.md)).

## Do / Don't

- DO clamp a STOREC count yourself if your code relies on PRM behaviour
  only: above 8 the result (8 bytes) is measured, not documented.
- DO expect stale upper halves in D registers that AMMX code used: a
  `MOVE.L` does not clear them.
- DON'T rely on VPERM with E registers on another core without checking:
  it works on Core 12893 but the PRM page forbids it.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| PSUBUSB, PADDUSB, PAVGB, VPERM, C2P, MINTERM, STOREM, LOAD.W #imm and the CCR as the PRM pages | (M) | Core 12893 | AmmxSem, 536 inputs each (STOREM 512 masks), 0 differences |
| STOREC count > 8 writes 8 bytes | (M) | Core 12893 | AmmxSem, counts -8 to 16 |
| VPERM accepts E registers | (M) | Core 12893 | AmmxSem |
| MOVE.L keeps the upper half of Dn | (M) | Core 12893 | AmmxSem |
| E0-E23 kept across task switches under ApolloOS, SR bit 11 clear or set | (M) | Core 12893 | ERegSwitch, ApolloOS R10 development build |
