---
title: "68080 instruction fusing"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [official]
components: [cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [68080, fusing, optimizing]
related:
  - core/cpu-68080/execution-units.md
  - core/best-practices/independent-instruction-groups.md
sources:
  - "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update dec 2026)"
---

## Summary

The core turns certain pairs of instructions, and one triple, into a single
instruction with 64-bit data or 3 operands.

## Details

The instructions must follow each other directly. The list is from the manual and
is not confirmed for Core 12991.

| Instruction 1 | Instruction 2 | Remark |
|---|---|---|
| `move.l (an)+,(am)+` | `move.l (an)+,(am)+` | one move of 8 bytes |
| `move.l (an)+,dn` | `move.l (an)+,dm` | one read of 8 bytes |
| `move.l dn,(an)+` | `move.l dm,(an)+` | one write of 8 bytes |
| `clr.l (an)+` | `clr.l (an)+` | or use CLR8 |
| `move.l dn,dm` | `not dm` | also neg, addq, subq |
| `move.l dn,dm` | `addi.l #,dm` | also subi |
| `move.l dn,dm` | `add dx,dm` | also sub, and, or, eor |
| `move.l dn,dm` | `bchg dx,dm` | also bset, bclr |
| `move.l dn,dm` | `andi.w #,dm` | |
| `move.l dn,dm` | `asr #,dm` or `asr dx,dm` | also asl, lsl, lsr, rol, ror; not roxl, roxr |
| `moveq #,dn` | `and dx,dn` | also or |
| `moveq #,dn` | `move.b (ea),dn` or `move.w (ea),dn` | or use MOVZ |
| `move.l (ea),dn` | `extb.l dn` | also swap |
| `move.w (ea),dn` | `ext.l dn` | or use MOVS |
| `ext.w dn` | `ext.l dn` | or use EXTB.L |
| `subq.l #1,dn` | `bne.s` | or use DBF.L, which is better |

The triple is `move.l dm,dn` + `ext.w dn` + `ext.l dn`.

That the core fuses pairs, and that the two instructions belong next to each other,
is confirmed (G, coding guidelines rule 3). The list of pairs is not.

### Copies that overlap

Two fused `move.l (an)+,(am)+` read 8 bytes before they write (G). A forward copy
to an address less than 8 bytes after its source gives another result than two
separate moves:

```asm
; wrong: meant to repeat the long at (a0)
    lea     4(a0),a1
    move.l  (a0)+,(a1)+
    move.l  (a0)+,(a1)+     ; fused: takes the old second long

; right
    move.l  (a0),d1
    move.l  d1,(a1)+
    move.l  d1,(a1)+
```

### A short branch over one instruction

The manual says that the core runs `bcc.s` over exactly one instruction as a
conditional instruction, without a branch:

```asm
    cmp.l   d1,d0
    bge.s   .skip
    move.l  d1,d0           ; only when d0 < d1
.skip:
```

## Differences from AmigaOS / AROS / 68060

- The 68000-68060 do not fuse instructions.

## Do / Don't

- DO write the two instructions of a pair back to back.
- DON'T copy forward over less than 8 bytes with pairs of `move.l`.
- DO prefer one new instruction (CLR8, MOVE16, MOVZ, MOVS, DBF.L) over a pair: it
  is shorter and does not depend on fusing.
