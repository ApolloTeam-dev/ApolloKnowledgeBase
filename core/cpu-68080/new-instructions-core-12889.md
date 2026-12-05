---
title: "New 68080 instructions measured on Core 12889"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured, official]
measured_on: "Core 12889"
components: [cpu-68080]
applies_to:
  core: "Core 12889"
  os: [any]
tags: [68080, instructions, clr8, clr16, memset, clear, movs, movz, move2, movex, moviw, bcc-s-plus, ccr, core-12889]
related:
  - core/cpu-68080/new-instructions-core-12883.md
  - core/cpu-68080/decoder/int-0.md
  - core/cpu-68080/isa-notes-measured.md
  - core/saga-registers/system.md
sources:
  - "Gunnar (core developer), answers on CLR8/CLR16, nEA, AA/BB/CC and D, relayed by WDrijver, 2026-12-04"
  - "Gunnar (core developer): MOVE2 is meant to set the same flags as two MOVEs (a write to An sets none), relayed by WDrijver, 2026-12-05"
  - "Gunnar (core developer): CLR8/CLR16 with d16(An) on Core 12889 is a core fault; both it and the MOVE2 flags will be fixed in a future core, relayed by WDrijver, 2026-12-05"
  - "WDrijver, the core number in CORE REVISION ($DFF3EA), 2026-12-04"
  - "ApolloOS-Port test/tools/Isa12889.c (branch isa12889-probe, cbf19e5e), run on a V4 with Core 12889 under ApolloOS R9.9-RC04, 2026-12-04"
  - "ApolloOS-Port test/tools/ClrBench.c (branch isa12889-probe), Core 12889, 2026-12-05"
  - "ApolloOS-Port test/tools/Peep080.c (main, 365b08c4): every WB080 phase-2 rewrite and targeted MOVE2 cases against the classic code, Core 12889, 2026-12-05"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update nov 2026), core/cpu-68080/prm/"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), guidelines for AI rule 6"
---

## Summary

What the new 68080 instructions of the Core 12883 decoder sheet do on Core
12889: the field meanings from the core developer, and memory, registers and
condition codes measured on hardware. CLR8/CLR16 with `d16(An)` clear at the
wrong address on this core.

## Details

### Field meanings (G, 2026-12-04)

For the `$0E00` forms of [decoder/int-0.md](decoder/int-0.md):

- `nEA`: every effective address except the double-indirect `([...])` modes.
- `-(An)` and `(An)+` step by the size of the access: 8 for CLR8 and
  MOVE2.L, 16 for CLR16.
- `AA` extends the register of the first EA, `BB` extends Reg-B, `CC`
  extends Reg-C (MOVE2 has three register fields A, B and C), to reach all 32
  data registers. For D0-D7 and A0-A7 they are `00`.
- `D` is the direction: `0` = memory read, `1` = memory write.

The core number of the running core is in CORE REVISION, `$DFF3EA` (a word;
12889 = `$3259`) (WDrijver, 2026-12-04). A decoder sheet belongs to one core
and a later core can drop an instruction, so test for the exact core numbers
a program was checked on, not for "12889 or higher".

### Measured on Core 12889 (M)

Method: `C:Isa12889` builds each instruction from the encodings below in a
buffer, loads all registers, sets the CCR to `$00` and to `$1F` in turn,
runs the instruction and stores the registers and the CCR. Every encoding is
the sheet's with `AA=BB=CC=00`; ext = extension word.

| Instruction | Words | Result | CCR |
|---|---|---|---|
| `CLR8 (A0)` | `0E10 081E` | 8 bytes at A0 cleared | unchanged |
| `CLR8 (A0)+` | `0E18 081E` | 8 bytes cleared, A0 + 8; same at A0 offsets 0-8 and 12 (any alignment) | unchanged |
| `CLR8 -(A0)` | `0E20 081E` | A0 - 8, then 8 bytes cleared | unchanged |
| `CLR16 (A0)`, `(A0)+`, `-(A0)` | `0E50`/`0E58`/`0E60 081E` | 16 bytes cleared, step 16, any alignment | unchanged |
| `CLR8 4(A0)`, ext then displacement | `0E28 081E 0004` | **8 bytes cleared at A0 + $081E**, not at A0 + 4 | unchanged |
| `CLR8 4(A0)`, displacement then ext | `0E28 0004 081E` | nothing cleared | unchanged |
| `CLR16 4(A0)` | `0E68 081E 0004` | **16 bytes cleared at A0 + $081E** | unchanged |
| `MOVS.B (A0),D1` | `0E10 1014` | D1 = byte sign-extended to long | X kept, N Z from the result, V=C=0 |
| `MOVS.W 2(A0),D1` | `0E68 1014 0002` | D1 = word at A0+2 sign-extended | as above |
| `MOVS.B (A0)+,D1` | `0E18 1014` | A0 + 1 | as above |
| `MOVZ.B (A0),D1` / `MOVZ.W` | `0E10 1016` / `0E50 1016` | zero-extended to long | as above |
| `MOVS.W D1,(A0)` (D=1) | `0E50 1814` | **4 bytes written: D1.W sign-extended to long**; D1 unchanged | N Z from the long, V=C=0 |
| `MOVS.B D1,(A0)` (D=1) | `0E10 1814` | 4 bytes: D1.B sign-extended to long | as above |
| `MOVEX.W (A0),D1` | `0E50 1010` | low word of D1 = the word byte-swapped, upper word kept | X kept, N Z from the result, V=C=0 |
| `MOVEX.L (A0),D1` | `0E90 1010` | D1 = the long with its 4 bytes reversed | as above |
| `MOVEX.W D1,(A0)` (D=1) | `0E50 1810` | the word of D1 byte-swapped in memory | **N Z from the swapped value** |
| `MOVE2.L (A0),D1:D2` | `0E90 1402` | D1 = (A0), D2 = 4(A0) | **N Z from the second value (D2)**, V=C=0, X kept |
| `MOVE2.L (A0)+,D1:D2` | `0E98 1402` | as above, A0 + 8 | as above |
| `MOVE2.L D1:D2,(A0)` (D=1) | `0E90 1C02` | (A0) = D1, 4(A0) = D2 | **N Z from D2** |
| `MOVE2.L D1:D2,-(A0)` | `0EA0 1C02` | A0 - 8, D1 at the lower address | as above |
| `MOVE2.L (A0),D1:A1` | `0E90 1409` | Reg-C = 9 is A1: bit 3 of Reg-B and Reg-C selects an address register | as above |
| `MOVE2.W` / `MOVE2.B (A0),D1:D2` | `0E50` / `0E10 1402` | only the low word / byte of D1 and D2 loaded, upper part kept | as above |
| `MOVE2.L 8(A0),D3:D4` | `0EA8 3404 0008` | D3 = 8(A0), D4 = 12(A0): ext then displacement | **N Z from D4**, V=C=0, X kept |
| `MOVE2.L D1:D2,8(A0)`, `-8(A0)`, `8(A7)` | `0EA8 1C02 0008`, `0EA8 1C02 FFF8`, `0EAF 1C02 0008` | 8(A0) = D1, 12(A0) = D2 | **N Z from D2** |
| `MOVE2.L`, PRM encoding (what vasm 2.0g writes) | `0E90 1091`, store `1891` | same as the sheet encoding | same |
| `MOVIW.L #-2,D1` | `323D FFFE` | D1 = $FFFFFFFE | same as `MOVE.L #-2,D1` |
| `ADDIW.L #-2,D1`, `#$7FFF` | `06C1 FFFE` / `7FFF` | same as `ADDI.L` | same as `ADDI.L` (D1 = 1 and D1 = -2) |
| `CMPIW.L #-2,D1` | `4E01 FFFE` | - | same as `CMPI.L` (D1 = 1 and D1 = -2) |
| `EXTB.L D1` | `49C1` | same as `EXT.W` + `EXT.L` | same |
| `EXTUB.L D1` | `4BC1` | same as `MOVEQ #0` + `MOVE.B` + `MOVE.L` | same |
| `MOVE.W T(PC,D1.W*2),D2` | `343B 1206` | T[D1] (scaled index) | - |
| `BRA.S+`, `Bcc.S+`, `BSR.S+` +200, +254, -200 | `6049`, `6649`, `6149`, `607F`, `60B9` | land exactly; a not-taken `BNE.S+` falls through | not affected |

Comparison with the classic forms: MOVIW.L, ADDIW.L, CMPIW.L, EXTB.L,
EXTUB.L, MOVS.B (against `MOVE.B` + `EXTB.L`) and the MOVE2.L load (against
two `MOVE.L`) give the same registers and the same CCR, with the CCR `$00`
and `$1F` before.

### MOVE2 with d16(An), and its condition codes (M)

`C:Peep080` (ApolloOS-Port `test/tools/Peep080.c`) runs a classic sequence
and its 68080 replacement from the same state (all 16 registers into a
128 KB buffer, the CCR random, interrupts off) and compares registers, CCR
and memory.

- **MOVE2.L with d16(An) works**, load and store, unlike CLR8/CLR16: the
  extension word comes first, then the displacement. Measured against two
  MOVE.L: 52 load and 77 store sites of a real program (workbench.library,
  bases A0, A2-A5 and A7, displacements 4 to 2516), 32 random states each,
  plus targeted cases with displacements +8 and -8, bases A0 and A7, and the
  two values 0, 5 and $80000000 in every combination: all equal.
- **N and Z come from Reg-C**, the value at the higher address: with
  D1:D2 = 0:5 Z is 0, with 5:0 Z is 1, with $80000000:5 N is 0. V and C are
  0, X is kept. **Also when Reg-C is an address register.** Two classic
  moves set no flags for a write to An (MOVEA), so MOVE2 equals two MOVEs
  only for stores to d16(An), (An) and (An)+, and for loads whose Reg-C is
  a data register. Measured against two MOVE.L/MOVEA.L (loads of 8(A0),
  the CCR set by TST.L before, values 0/5/$80000000):

  | Load | Two classic moves | MOVE2 on Core 12889 |
  |---|---|---|
  | `D3:D4`, `A3:D4` | N Z from D4 | from D4: equal |
  | `D3:A4` | N Z from D3 (MOVEA sets none) | **from A4** |
  | `A3:A4` | **unchanged** | **set from A4** |

- **`MOVE2.L Ra:Rb,-(An)` differs from two pushes.** It stores Ra at the
  lower address, like `MOVE.L Rb,-(An)` then `MOVE.L Ra,-(An)`, but takes N
  and Z from Rb, while the two pushes leave them from Ra (the last push).
  Measured: with Ra:Rb = 0:5 the pushes give Z=1, MOVE2 gives Z=0.

### Speed of clearing memory (M)

`C:ClrBench` (ApolloOS-Port, branch `isa12889-probe`), Core 12889: clear n
bytes with a DBF loop per 16 bytes; cycles per call (CCC clock counter,
median of 31), cache warm. Cold (512 KB read in between) adds 10-80 cycles
for every variant alike.

| Size, destination offset | 2x AMMX `STORE Dn,(An)+` | 4x `MOVE.L Dn,(An)+` | 1x `CLR16 (An)+` | 2x `CLR8 (An)+` |
|---|---|---|---|---|
| 112 B, +0 / +3 | 39 / 45 | 39 / 45 | 39 / 39 | 46 / 46 |
| 1 KB, +0 / +3 | 153 / 216 | 153 / 216 | 153 / 153 | 217 / 217 |
| 64 KB, +0 / +3 | 8434 / 12312 | 8279 / 12312 | 8278 / 8308 | 12313 / 12313 |

- 8-byte aligned (offsets 0 and 8): STORE, fused MOVE.L pairs and CLR16
  are equally fast, about 7.9 bytes per cycle: the write path is the limit,
  not the instruction.
- Misaligned (offset 3): CLR16 keeps full speed; STORE and MOVE.L pairs are
  about 1.5x slower.
- CLR8 is the slowest at any alignment: 4.7 bytes per cycle at 1 KB and 5.3 at 64 KB, no faster than STORE or MOVE.L pairs at offset 3.
- All four clear exactly right at lengths 16-320 and offsets 0-15.

Not measured: EXTUW.L (`$4DC0`, not in the Core 12883 sheet); CLR32, MOVE8/16/32 and the
other planned or new forms of the sheet.

### Acknowledged faults, to check on the next core (G, 2026-12-05)

The core developer confirmed both points below and plans to change them in
a future core. Until a core is measured with the change, code must work
with the Core 12889 behaviour. On every new core, run the measurements of
this note again (C:Isa12889, C:Peep080) and update this section:

| # | Form | Core 12889 (M) | Intended (G) | What to measure on the next core |
|---|---|---|---|---|
| 1 | CLR8/CLR16 `d16(An)` | clears at An+$081E (the extension word is taken as the displacement); with the displacement first it clears nothing | clears 8/16 bytes at An+d16 (a core fault) | `CLR8 4(A0)` and `CLR16 4(A0)` in both word orders, with guard bytes |
| 2 | MOVE2 condition codes | N Z always from Reg-C, also when Reg-C is An, and for `Ra:Rb,-(An)` | "transparent": the same flags as two MOVEs, so no flags for a write to An, and the flags of the last write for `-(An)` | loads `D3:A4` and `A3:A4`, store `Ra:Rb,-(An)`, against two MOVE.L/MOVEA.L |

## Differences from AmigaOS / AROS / 68060

- None of these forms exist on the 68000-68060. On an older 68080 core the
  `$0E00` area decodes as MOVES (privileged) or as other forms.
- CLR.L sets Z and clears N, V and C; CLR8 and CLR16 leave the CCR
  unchanged. Replacing two CLR.L by one CLR8 is only exact where the flags
  are not read afterwards.
- The PRM says MOVE2 takes its condition codes from b, the first register.
  On Core 12889 N and Z come from the second register (Reg-C, the higher
  address), always: the same as two MOVEs in address order, except for a
  load into an address register (MOVEA sets no flags) and two pushes to
  -(An). The core developer's intent is that MOVE2 sets the same flags as
  two MOVEs (G, 2026-12-05), so these three cases may change in a later
  core.
- The PRM has MOVS/MOVZ only as LineA instructions with a load form. The
  Core 12883 sheet encoding works on Core 12889 and has a store form, which
  writes a long.

## Do / Don't

- DO clear blocks with CLR16 on `(An)`, `(An)+` or `-(An)`: as fast as STORE or MOVE.L pairs when 8-byte aligned, 1.5x faster when not, and no zero register.
- DO use CLR8 and CLR16 for memory clears, as the coding guidelines say (G, guidelines for AI rule 6): CLR16 for the bulk, CLR8 for an 8-byte rest. CLR8 was the slowest form in the measurements above (M), so don't clear a large block with CLR8 alone.
- DON'T expect CLR16 to beat STORE on an aligned destination.
- DON'T use CLR8/CLR16 with `d16(An)` on Core 12889: they clear at
  `An + $081E`, so memory 2 KB away is destroyed (a core fault, to be fixed:
  see "Acknowledged faults").
- DO use MOVE2.L with d16(An) on Core 12889: it works for loads and stores (ext word, then displacement).
- DO treat MOVE2 as two MOVE.L in address order for the condition codes when Reg-C is a data register or the destination is memory (not -(An)); DON'T rely on the PRM's "flags from b".
- DON'T rely on the flags after a MOVE2 load into an address register, or after MOVE2 to -(An): Core 12889 sets them from Reg-C, two MOVEs would not, and the intended behaviour is the latter.
- DON'T replace two MOVE.L pushes to -(An) by MOVE2 where N or Z is read afterwards: MOVE2 takes them from the other register.
- DO write these forms as words (`dc.w`): vasm 2.0g does not know CLR8 and
  CLR16, writes MOVS/MOVZ in the old LineA form, and writes MOVE2 in the PRM
  layout.
- DO check for the exact core number in `$DFF3EA` before using these forms.
