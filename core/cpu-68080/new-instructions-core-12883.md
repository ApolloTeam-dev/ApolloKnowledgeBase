---
title: "New and changed 68080 instructions in Core 12883+"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12883+"
  os: [any]
tags: [68080, instructions, decoder, ammx, fpu, pipes, core-12883]
related:
  - core/cpu-68080/decoder/index.md
  - core/cpu-68080/prm/index.md
  - core/cpu-68080/superscalar-issue.md
  - core/cpu-68080/isa-notes-measured.md
  - core/best-practices/simple-1-cycle-instructions-first.md
sources:
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods for development Core 12883, sources/official/cpu-decoder/ (relayed by WDrijver, 2026-12-02)"
  - "Gunnar (core developer), explanation of the decoder sheet's colours, 2026-12-02 (relayed by WDrijver)"
  - "Gunnar (core developer), answers on PR 102: the cpu-decoder is leading for the pipes; a PRM update with function and cost of the new instructions is expected; only the latest development core release is relevant; vasm needs an update and AKB will be notified, 2026-12-02 (relayed by WDrijver)"
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update nov 2026), core/cpu-68080/prm/"
  - "ApolloOS-Port docs/perf/finding-core12883-decoder.md, comparison of the sheet with the PRM (WDrijver, 2026-12-02)"
---

## Summary

The decoder pages now follow the sheet for development Core 12889. It marks
MOVE8, MOVE32 (with their .bm/.wm forms) and TOUCH as planned again; the
table below notes MOVE8 and MOVE32.

The core developer's decoder sheet for development Core 12883 lists opcode
forms that the PRM does not have, some with other names or meanings than in
the PRM, and marks which instructions can issue in the second pipe. This
file lists those differences. The sheet gives encodings only: what the new
instructions do and what they cost is not documented yet.

## Details

### Reading this file

- Every fact comes from the decoder sheet (G), compared with the PRM
  (official). "Implemented" means not grey in the sheet for Core 12883;
  "planned" means grey: not yet implemented (G).
- No per-instruction "introduced in core" is kept: each decoder sheet
  belongs to one core release, and for development cores only the latest
  release counts, since all developers work on it (G, 2026-12-02). When a
  new sheet arrives, regenerate the decoder pages and update this file to
  that core; do not keep older development cores apart.
- Behaviour on older cores is not recorded. When a core becomes a
  **release** core, the core developer marks it specifically for AKB to
  record (G, 2026-12-02); until then everything here describes the latest
  development core only.
- Encodings: [decoder/index.md](decoder/index.md). Semantics in the right
  column are the names in the sheet, not descriptions; where nothing more
  is known, it says so.

### New forms (not in the PRM)

| Instruction(s) | Encoding (decoder file) | Status in Core 12883 | Known about it |
|---|---|---|---|
| MAAC.L, MSAC.L, MASAC.L, MSSAC.L, MAAAC.L (32×32→64) | `$4C00`+EA, [int-4.md](decoder/int-4.md) | implemented | Name: multiply with accumulate/subtract into a 64-bit result; fields for registers, a shift and accumulator selection. Semantics and timing not documented. |
| FADD, FSUB, FSUBR, FMUL, FDIV, FSQRT, FNEG, FABS, FCMP, FRECI `(ea),FB,FD` | `$FE00` space with A/B/D bank bits, [3dnow.md](decoder/3dnow.md) | implemented | Sheet name "3DNOW": FPU operations with three operands in the AMMX encoding space; FRECI is a reciprocal. Packed or scalar: not documented. |
| MOVS.B/W, MOVZ.B/W (sign and zero extending loads) | `$0E00`/`$0E40`+nEA, [int-0.md](decoder/int-0.md) | implemented, 2nd/3rd pipe | Not the PRM's LineA MOVS/MOVZ (which no released core has): a new encoding without the Apollo bit. |
| MOVE.byte, MOVE.word, MOVE.tripple, MOVE.long | `$0EC0`+nEA, [int-0.md](decoder/int-0.md) | **planned** | Moves of 1, 2, 3 and 4 bytes (by the names). |
| MOVE16 (AMMX) and its .bm/.wm forms | `$0EC0`+nEA, [int-0.md](decoder/int-0.md) | implemented | By the names: memory moves of 16 bytes, with byte or word masks. Not documented. |
| MOVE8, MOVE32 (AMMX) and their .bm/.wm forms | `$0EC0`+nEA, [int-0.md](decoder/int-0.md) | implemented in the Core 12883 sheet; **planned** in the Core 12889 sheet | By the names: memory moves of 8/32 bytes, with byte or word masks. Not documented. |
| CLR8, CLR16 | `$0E00`/`$0E40`+nEA, [int-0.md](decoder/int-0.md) | implemented | Not documented. |
| CLR32 | `$0E80`+nEA, [int-0.md](decoder/int-0.md) | **planned** | Not documented. |
| MOV16Count, MOV16Count.WM | `$04C0`/`$0CC0`+nEA with a count register, [int-0.md](decoder/int-0.md) | implemented | By the name: MOVE16 with a count. Not documented. |
| PABS.B, PABS.W | AMMX extension `$0E`/`$0F`, [ammx.md](decoder/ammx.md) | implemented | Vector absolute value (by the name). |
| PADDss.W, PSUBss.W, PSUBus.B | AMMX extension `$15`, `$17`, `$16`, [ammx.md](decoder/ammx.md) | implemented | Saturating add/subtract; see "Changed" below. |
| MOVZ2.B, MOVZ2.W | `$0E00`/`$0E40`+nEA, [int-0.md](decoder/int-0.md) | **planned** | The PRM lists MOVZ2; the sheet marks it planned for this core. |
| HINT (cc) | `$5xFF`, [int-5-7.md](decoder/int-5-7.md) | **planned** | Not documented. |
| RPC | `$4E78`, [int-4.md](decoder/int-4.md) | implemented | Not documented. |
| BGND | `$4AFA`, [int-4.md](decoder/int-4.md) | implemented | The CPU32 background-debug opcode; behaviour on the 68080 not documented. |

### Assembler support

vasm does not know the new mnemonics yet; it needs an update. The Apollo
team will notify AKB when the update is done, so that it can be validated
and recorded here (G, 2026-12-02). Until then a new form can only be
written as raw opcode words (`.short`/`dc.w`) taken from the decoder
pages.

### Changed or renamed against the PRM

- **Saturating word add is signed.** At the encodings where the PRM has
  PADDUSB and PADDUSW (unsigned saturated), the sheet has PADDus.B
  (unsigned, byte) and **PADDss.W (signed, word)**, plus PSUBus.B and
  PSUBss.W (G). Code written from the PRM's PADDUSW (unsigned) gets signed
  saturation on Core 12883+. How older cores behave is not recorded (see
  "Reading this file").
- Same encoding, new name: STOREILM → **STOREM2**, PACK3216 → **PACKPIX**,
  UNPACK1632 → **UNPACKPIX** (PACKPIX/UNPACKPIX may also have changed
  meaning: not documented), TRANS → TRANS-Hi / TRANS-LO / TRANSi-LO,
  LSdQ → LSR.Q / LSL.Q. TRANS-Hi, TRANS-LO and TRANSi-LO are since marked
  discontinued (G, 2026-12-17; [decoder/ammx.md](decoder/ammx.md)).
- The PRM's `abs`/`min`/`max`/`andn` (`$0E81`) are not in the sheet,
  consistent with [isa-notes-measured.md](isa-notes-measured.md).

### Second (and third) pipe

128 integer forms can issue in the second pipe, and on cores with three
pipes in the second and third (G):

- yes: MOVE/MOVEA (also to and from B registers), MOVEQ, LEA/PEA, CLR, TST,
  NEG, NOT, SWAP, EXT/EXTB/EXTUB/EXTUW, ADD/SUB/AND/OR/EOR/CMP in all forms
  listed, the immediate forms (ADDI/SUBI/ANDI/ORI/EORI/CMPI, ADDIW/CMPIW),
  ADDQ/SUBQ, shifts and rotates on registers, BTST/BCHG/BCLR/BSET, the new
  MOVS/MOVZ, **BRA, JMP and DBF**;
- no (first pipe only): Bcc, BSR, JSR, RTS, RTE, DBcc other than DBF, Scc,
  MUL, DIV, the bit-field instructions, MOVEM, MOVEP, MOVE16, MOVEX, MOVE2,
  CAS/CAS2, ADDX/SUBX, ABCD/SBCD, CHK, and all AMMX and FPU instructions.

The sheet does not mark Bcc, BSR, JSR and RTS for the second pipe, where
the older [superscalar-issue.md](superscalar-issue.md) list has them. The
decoder sheet is leading (G, 2026-12-02): on Core 12883+ they issue in
the first pipe only.

### Function and cost of the new instructions

Not documented yet. An update of the 68080 PRM with the function and
cost of the new instructions is expected (G, 2026-12-02); this file and
[prm/](prm/index.md) are to be updated from it.

## Differences from AmigaOS / AROS / 68060

- None of these forms exist on the 68000–68060; on older 68080 cores they
  may not exist either. The planned ones exist on no core yet.
- PADDss.W saturates signed, where the PRM's PADDUSW (same encoding)
  saturates unsigned.

## Do / Don't

- DO target the latest development core for these forms (G); if a program
  must also run on release cores, check the core and keep a path without
  them.
- DO close counted loops with DBF ([close-loops-with-dbra.md](../best-practices/close-loops-with-dbra.md)):
  the sheet marks DBF for the second pipe (G).
- DON'T use a planned form, or rely on a meaning taken only from a name in
  the sheet, until the PRM update documents it.
- DON'T reach for these to replace simple 1-cycle instructions without a
  measured baseline: [simple-1-cycle-instructions-first.md](../best-practices/simple-1-cycle-instructions-first.md).
