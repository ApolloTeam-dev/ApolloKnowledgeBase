---
title: "New 68080 instructions measured on Core 12893"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured, official]
measured_on: "Core 12893"
components: [cpu-68080]
applies_to:
  core: "Core 12893"
  os: [any]
tags: [68080, instructions, clr8, clr16, clr32, memset, clear, movs, movz, move2, movex, moviw, move16, bcc-s-plus, ccr, core-12893]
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
  - "ApolloOS-Port test/tools/Isa12889.c (main, 26e67d3a), 101 tests one at a time, on a V4 Unicorn with Core 12893 under ApolloOS R9.9-RC04, 2026-12-06"
  - "ApolloOS-Port test/tools/Peep080.c with the 394 cases of tools/wb080/peep080gen.py and the 5 of tools/wb080/move2flags.py, Core 12893, 2026-12-06"
  - "ApolloOS-Port test/asm/ApolloClrMeasure.s 1.0 (main, 290d87e9), Core 12893, 2026-12-06; reviewed by Gunnar, his check in the FPGA simulator pending"
  - "TuKo1982, findings on MOVE16 (AMMX), CLR32 and MOVE2 on Core 12893, relayed by WDrijver, 2026-12-06"
  - "Gunnar (core developer): the addressing modes MOVE16 (AMMX) supports today, relayed by WDrijver, 2026-12-06"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update nov 2026), core/cpu-68080/prm/"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), guidelines for AI rule 6"
---

## Summary

What the new 68080 instructions of the decoder sheet do on Core 12893: the
field meanings from the core developer, and memory, registers, condition
codes and clearing speed measured on hardware. Changed since Core 12889:
CLR8/CLR16 with `d16(An)` clear at An+d16, MOVE2 loads into an address
register set the flags like two MOVEs, and CLR16 to a 16-byte aligned
address is faster. On Core 12893 MOVE16 (AMMX) with a `-(An)` or Vn
destination does not work as specified, a `d16(An)` destination is not
supported, and CLR32 does nothing.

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
12893 = `$325D`) (WDrijver, 2026-12-04). A decoder sheet belongs to one core
and a later core can drop an instruction, so test for the exact core numbers
a program was checked on, not for "12893 or higher".

### Measured on Core 12893 (M)

Method: `C:Isa12889` builds each instruction from the encodings below in a
buffer, loads all registers, sets the CCR to `$00` and to `$1F` in turn,
runs the instruction and stores the registers and the CCR. Each test runs on
its own. Every encoding is the sheet's with `AA=BB=CC=00`; ext = extension
word. Every result is the same as on Core 12889 except the two
`d16(An)` clears.

| Instruction | Words | Result | CCR |
|---|---|---|---|
| `CLR8 (A0)` | `0E10 081E` | 8 bytes at A0 cleared | unchanged |
| `CLR8 (A0)+` | `0E18 081E` | 8 bytes cleared, A0 + 8; same at A0 offsets 0-8 and 12 (any alignment) | unchanged |
| `CLR8 -(A0)` | `0E20 081E` | A0 - 8, then 8 bytes cleared | unchanged |
| `CLR16 (A0)`, `(A0)+`, `-(A0)` | `0E50`/`0E58`/`0E60 081E` | 16 bytes cleared, step 16, any alignment | unchanged |
| `CLR8 4(A0)`, ext then displacement | `0E28 081E 0004` | 8 bytes cleared at A0 + 4 (Core 12889: at A0 + $081E) | unchanged |
| `CLR8 4(A0)`, displacement then ext | `0E28 0004 081E` | nothing cleared | unchanged |
| `CLR16 4(A0)`, ext then displacement | `0E68 081E 0004` | 16 bytes cleared at A0 + 4 (Core 12889: at A0 + $081E) | unchanged |
| `CLR32 (A0)`, `(A0)+`, `-(A0)`, `16(A0)` | `0E90`/`0E98`/`0EA0 081E`, `0EA8 081E 0010` | **nothing cleared**, A0 unchanged | unchanged |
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
| `MOVE2.L (A0),D1:A1` | `0E90 1409` | Reg-C = 9 is A1: bit 3 of Reg-B and Reg-C selects an address register | see "MOVE2 condition codes" |
| `MOVE2.W` / `MOVE2.B (A0),D1:D2` | `0E50` / `0E10 1402` | only the low word / byte of D1 and D2 loaded, upper part kept | as above |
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

`C:Peep080` (ApolloOS-Port `test/tools/Peep080.c`) runs a classic sequence
and its 68080 replacement from the same state (all 16 registers into a
128 KB buffer, the CCR random, interrupts off) and compares registers, CCR
and memory. On Core 12893 all 394 cases from a real program (the 68080
workbench.library 46.3 of ApolloOS R10) are equal, 32 random states each:
MOVS; MOVE2 loads and stores with `(An)`, `(An)+` and `d16(An)`
(displacements 4 to 2516, bases A0, A2-A5 and A7); CLR8/CLR16 runs on
`(An)+` and `-(An)`; and 26 runs of `CLR.L d(An)` replaced by CLR8/CLR16
`d(An)`.

### MOVE2 condition codes (M)

**N and Z come from Reg-C**, the value at the higher address: with D1:D2 =
0:5 Z is 0, with 5:0 Z is 1, with $80000000:5 N is 0. V and C are 0, X is
kept. Against two classic moves (Peep080, 64 random states each, the whole
CCR compared):

| Case | Two classic moves | Core 12893 |
|---|---|---|
| load `8(A0),D3:D4` | N Z from D4 | equal |
| load `8(A0),D3:A4` | N Z from D3 (MOVEA sets none) | **equal** (Core 12889: N Z from A4) |
| load `8(A0),A3:A4` | unchanged | **equal** (Core 12889: N Z set from A4) |
| store `D1:D2,8(A0)` | N Z from D2 | equal |
| `MOVE2.B/.W/.L D1:D2,-(A0)` | `MOVE D2,-(A0)` then `MOVE D1,-(A0)`: N Z from D1 | **N Z from D2**, in all three sizes |

For the three `-(A0)` sizes: with D1 = $FFFFFF80 and D2 = 1 the two pushes
set N, MOVE2 clears it.

### MOVE16 (AMMX)

`$0EC0`+nEA, extension `$5400`+EA-B ([decoder/int-0.md](decoder/int-0.md)),
16 bytes. **nEA is the source and EA-B the destination** (M): `0ED1 5410`
copies the 16 bytes at (A1) to (A0). The decoder sheet allows every EA in
both fields; the core developer lists what MOVE16 supports today (G,
2026-12-06). Measured on Core 12893 with C:Isa12889, source $11..$20 or
$21..$30, CCR `$00` and `$1F` in:

| Mode | Supported (G) | Core 12893 (M) |
|---|---|---|
| source Vn (V0-V31) | yes | `0EC1 5410` after LOAD.Q of D1 and D2: writes the 16 bytes of the pair D1:D2. Right in 13 of 14 runs; in one run (both CCR passes) nothing was written |
| source `(An)`, `(An)+`, `-(An)` | yes | right; `(An)+` steps by +16, `-(An)` by -16 |
| source `d16(An)` | yes | right |
| source `$abs.l` | yes | right (`0EF9 5410` + the address) |
| destination Vn (V0-V31) | yes | **nothing loaded**: after `0ED1 5401` (to D1) D1, D2 and D3 are unchanged |
| destination `(An)`, `(An)+` | yes | right; `(An)+` steps by +16 |
| destination `-(An)` | yes | **wrong**: `0ED1 5420` writes at A0, not at A0-16, and A0 is unchanged |
| destination `d16(An)` | **no** | `0ED1 5428 d16` writes at A0, and the displacement word is not part of the instruction: the CPU runs it as the next instruction. With d16 = `$4E71` it ran as a NOP; with `$0010` as `ORI.B`, and the test program crashed (Line-F emulator error, then a CHK error at a wild PC) |

No form changed the CCR. V0-V31 are the 32 AMMX registers; which V number
selects which D or E register, and how the AA/BB bits extend the register
field here, is not documented yet: only D1 (V1, AA = BB = 0) was measured.

TuKo1982 reported on Core 12893 (2026-12-06) the same `-(An)` and
`d16(An)` destination results, `move16 Vn,d16(An)` with longs 2-3 wrong in
3 of 4 runs (`d16(An)` is not a supported destination), and a CCR change
from `$1F` to `$00`, not reproduced here.

### Speed of clearing memory (M)

`ApolloClrMeasure 1.0` (ApolloOS-Port `test/asm/ApolloClrMeasure.s`): one
asm file without macros, subroutines or unrolling, reviewed by the core
developer, whose check in the FPGA simulator is pending. Per variant, size
and destination offset from a 16-byte aligned Fast RAM buffer, 31 rounds
of: fill with $FF, Disable, CCC, clear with one DBF per 16 bytes, CCC,
Enable, check the bytes and the guard bytes. Minimum cycles per call, two
runs alike, 0 errors:

| Size, offset | 2x AMMX `STORE Dn,(An)+` | 4x `MOVE.L Dn,(An)+` | 1x `CLR16 (An)+` | 2x `CLR8 (An)+` |
|---|---|---|---|---|
| 112 B, +0 / +3 / +8 | 24 / 29 / 24 | 24 / 29 / 24 | 17 / 21 / 21 | 24 / 29 / 24 |
| 1 KB, +0 / +3 / +8 | 138 / 200 / 138 | 138 / 200 / 138 | 74 / 136 / 136 | 138 / 200 / 138 |
| 64 KB, +0 / +3 / +8 | 8202 / 12296 / 8202 | 8202 / 12296 / 8202 | 4582-4585 / 8200 / 8200 | 8202 / 12296 / 8202 |

- Per 16 bytes at 64 KB: STORE, fused MOVE.L pairs and CLR8 take 2 cycles
  when 8-byte aligned and 3 at offset 3.
- **CLR16 to a 16-byte aligned address takes about 1.1 cycles per 16
  bytes**, about 14 bytes per cycle. At offsets 3 and 8 it takes 2.

Not measured: EXTUW.L (`$4DC0`, not in the Core 12883 sheet); MOVE8/32,
MOV16Count and the other planned forms of the sheet.

### Acknowledged faults (G, 2026-12-05), state on Core 12893

| # | Form | Core 12893 (M) | Intended (G) |
|---|---|---|---|
| 1 | CLR8/CLR16 `d16(An)` | **fixed**: clears at An+d16 (ext word, then displacement); Core 12889 cleared at An+$081E | clears at An+d16 |
| 2 | MOVE2 condition codes | **loads fixed** (like two MOVEs); `Ra:Rb,-(An)` still N Z from Rb in .B/.W/.L | the same flags as two MOVEs |

On every new core, run the measurements of this note again (C:Isa12889,
C:Peep080 with tools/wb080/move2flags.py, ApolloClrMeasure) and update it.

## Differences from AmigaOS / AROS / 68060

- None of these forms exist on the 68000-68060. On an older 68080 core the
  `$0E00` area decodes as MOVES (privileged) or as other forms.
- CLR.L sets Z and clears N, V and C; CLR8 and CLR16 leave the CCR
  unchanged. Replacing two CLR.L by one CLR8 is only exact where the flags
  are not read afterwards.
- The PRM says MOVE2 takes its condition codes from b, the first register.
  On Core 12893 N and Z come from the second register (Reg-C, the higher
  address): the same as two MOVEs in address order, also for loads into an
  address register, but not for `Ra:Rb,-(An)` (two pushes leave the flags
  of Ra).
- The PRM has MOVS/MOVZ only as LineA instructions with a load form. The
  Core 12883 sheet encoding works on Core 12893 and has a store form, which
  writes a long.
- The 68040/060 MOVE16 has only `(Ax)+,(Ay)+` and absolute forms; the AMMX
  MOVE16 at `$0EC0` takes two effective addresses.

## Do / Don't

- DO clear blocks with CLR16 on `(An)`, `(An)+` or `-(An)` with a 16-byte
  aligned destination: about 1.8x faster than STORE or MOVE.L pairs (M). At
  an 8-byte aligned destination CLR16 is as fast as they are; at an odd one
  it is 1.5x faster.
- DO use CLR8 and CLR16 for memory clears, as the coding guidelines say (G,
  guidelines for AI rule 6): CLR16 for the bulk, CLR8 for an 8-byte rest.
  CLR8 is as fast as STORE (M).
- DO use CLR8/CLR16 with `d16(An)` on Core 12893 (ext word, then
  displacement). DON'T on Core 12889 and 12891: they clear at `An + $081E`
  there.
- DON'T use CLR32: it clears nothing on Core 12893 (the sheet marks it
  planned).
- DO use MOVE16 (AMMX) only in the supported modes (G): source Vn,
  `(An)`, `(An)+`, `-(An)`, `d16(An)`, `$abs.l`; destination Vn, `(An)`,
  `(An)+`, `-(An)`. DON'T use a `d16(An)` destination: its displacement
  word runs as code.
- DON'T rely on a `-(An)` or Vn destination of MOVE16 (AMMX) on Core 12893:
  `-(An)` writes at An and leaves An unchanged, Vn loads nothing (M).
- DO use MOVE2.L with `d16(An)`: it works for loads and stores (ext word,
  then displacement).
- DO treat MOVE2 as two MOVEs in address order for the condition codes,
  except `Ra:Rb,-(An)`; DON'T rely on the PRM's "flags from b".
- DON'T replace two pushes to `-(An)` by MOVE2 where N or Z is read
  afterwards: MOVE2 takes them from the other register.
- DO write these forms as words (`dc.w`): vasm 2.0g does not know CLR8 and
  CLR16, writes MOVS/MOVZ in the old LineA form, and writes MOVE2 in the PRM
  layout.
- DO check for the exact core number in `$DFF3EA` before using these forms.
