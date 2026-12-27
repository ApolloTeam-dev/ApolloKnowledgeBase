---
title: Use fewer instructions, then the shortest encoding
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, code-size, encoding, immediates, addressing-modes]
related:
  - core/cpu-68080/execution-units.md
  - core/best-practices/code-size-and-placement.md
  - core/cpu-68080/prm/integer/moviw.md
  - core/cpu-68080/prm/integer/addiw.md
  - core/cpu-68080/prm/integer/cmpiw.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
---

## Goal

Speed and code size. A group is at most 16 bytes, so short instructions fit more
work in a cycle.

## Technique

1. **Use fewer instructions, even if one is longer** (G).

   ```asm
       add.l   #9,d0           ; good: one instruction

       addq.l  #8,d0           ; not good: two dependent instructions
       addq.l  #1,d0
   ```

2. **Then use the shortest encoding** (G):

   | Instruction | Size | Immediate | Destination |
   |---|---|---|---|
   | `move.l #imm,<ea>` | 6 bytes | any 32-bit value | any |
   | `moviw.l #imm,<ea>` | 4 bytes | sign-extended 16 bits | any |
   | `moveq #imm,Dn` | 2 bytes | sign-extended 8 bits | data register |
   | `clr.l <ea>` | 2 bytes | 0 | any |
   | `addi.l #imm,<ea>` | 6 bytes | any 32-bit value | any |
   | `addiw.l #imm,<ea>` | 4 bytes | sign-extended 16 bits | any |
   | `addq.l #imm,<ea>` | 2 bytes | 1-8 | any |
   | `cmpi.l #imm,<ea>` | 6 bytes | any 32-bit value | any |
   | `cmpiw.l #imm,<ea>` | 4 bytes | sign-extended 16 bits | any |

   Sizes are for a register or `(An)`-type destination.

3. **Walk memory with `(An)+`** instead of `d16(An)`: it is shorter and steps the
   pointer for free (G).

The core developer's list of instructions to use when possible: ADDIW.L, CMPIW.L,
MOVIW.L, MOVS, MOVZ and MOVE2 (G, guidelines for AI).

## Evidence

| Claim | Source |
|---|---|
| One long instruction is better than two short ones | (G) coding guidelines, rule 1 |
| Take the shortest instruction that does the job | (G) coding guidelines, rule 2 |

## When not to use

- When the shorter form needs an extra instruction: rule 1 comes first.
- When the code reads the same field again, `d16(An)` can be better than moving the
  pointer.
