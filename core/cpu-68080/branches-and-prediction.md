---
title: "68080 branches: which are fast, which are slow"
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, branches, prediction, bra, bsr, rts, dbra, jmp, jsr]
related:
  - core/best-practices/close-loops-with-dbra.md
  - core/cpu-68080/execution-units.md
  - core/cpu-68080/prm/integer/dbcc-l.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods (core/cpu-68080/decoder/index.md)"
  - "Gunnar (core developer), answers to Willem's questions on the coding guidelines, 2026-12-11 (relayed by WDrijver)"
---

## Summary

BRA, BSR, RTS and DBRA take about 1 cycle and can share it with other
instructions. Jumps to a calculated address take over 4 cycles (G).

## Details

### Fast: about 1 cycle (G, coding guidelines)

| Instruction | Remark |
|---|---|
| `bra.s`, `bra.w`, `bra.l` | never mispredicted; can be the last instruction of a group |
| `bsr.s`, `bsr.w`, `bsr.l` | can be the last instruction of a group |
| `dbra.w`, `dbra.l` | 16-bit or 32-bit counter in D0-D31; can be the last instruction of a group |
| `rts` | runs together with other instructions |
| `jsr $abs`, `jsr d16(pc)`, `jmp $abs`, `jmp d16(pc)`, `rtd` | done by the instruction cache and the branch target cache, early in the pipeline |

### Slow: over 4 cycles (G, coding guidelines)

`jmp (a0)`, `jmp 16(a1)`, `jsr 16(a2,d0)`: the EA unit computes the target.

### Conditional branches

- The core predicts branches (G).
- `bcc.s` reaches -128 to +126 bytes. Use `bcc.w` for more: the decoder sheet has
  no short form with a longer reach.

### The return address

Never change the return address on the stack: it is very bad practice and causes a
major slowdown (G).

## Differences from AmigaOS / AROS / 68060

- `dbra.l`, with a 32-bit counter, exists on the 68080 only.

## Do / Don't

- DO close loops with `dbra` or `dbra.l`, not with `subq` + `bne` (G, 2026-12-11).
- DO call with `bsr`, `jsr d16(pc)` or `jsr $abs` in hot code.
- DON'T push an address and use `rts` as a jump.
