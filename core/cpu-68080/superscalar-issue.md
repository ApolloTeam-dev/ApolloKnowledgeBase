---
title: 68080 superscalar issue and pairing
type: reference
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, superscalar, pairing, pipes, fusing, learning]
related:
  - core/cpu-68080/prm/superscalar.md
  - core/cpu-68080/prm/instruction-fusing.md
  - core/cpu-68080/pipeline-15-stages.md
  - core/best-practices/use-fusable-pairs.md
  - core/cpu-68080/decoder/index.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 2.1-2.4"
  - "Gunnar (core developer), answers to questions on the guidelines, 2026-11-03"
  - "Gunnar (core developer), on the decoder sheet: the cpu-decoder is leading for the 2nd pipe, 2026-12-02 (relayed by WDrijver)"
---

## Summary

The second pipe takes short single-cycle instructions only, two
instructions pair only when they
are independent (or fuse) and need at most one data-cache access, and pairing
only starts on the second pass over the code.

## Details

### What can go in the second pipe (G)

- At most 8 bytes long, BANK prefix included.
- Single-cycle: no mul, div, movem or fmovem.
- Not a system instruction (reset, stop, cache flush, move to/from ccr/sr).
- In practice: move, and, or, add, sub, cmp, ori, andi, subi, eori, cmpi,
  btst/bclr/bset/bchg, movea, jsr, jmp, rts, bsr, not, neg, swap, pea, clr,
  ext, lea, dbra, bcc, bra, moveq, suba, adda, cmpa, tst and the shifts.
- **From Core 12883 the decoder map is leading** (G, 2026-12-02): it
  lists per opcode form whether it can issue in the 2nd (and 3rd) pipe,
  see [decoder/index.md](decoder/index.md). It does **not** mark Bcc,
  BSR, JSR and RTS (nor DBcc other than DBF) for the 2nd pipe; BRA, JMP
  and DBF it does. Where the list above disagrees, the decoder map holds.
- Never in pipe 2:
  - addx, subx, negx (they need the flags from pipe 1, not ready mid-cycle);
  - bitfields;
  - memory-indirect modes `([bd,An],Xn,od)`.

### Pairing conditions

- The two instructions are fully independent, or form a fused pair (see
  [prm/instruction-fusing.md](prm/instruction-fusing.md)).
- Together they fit in one group of at most 16 bytes (some I-cache variants:
  18) (G, 2026-11-03). See [execution-units.md](execution-units.md).
- Together they need at most one data-cache access. Registers have no such
  limit (4–6 writes and 8–12 reads per cycle, G, 2026-12-11): keep work
  variables in registers, see
  [keep-work-variables-in-registers.md](../best-practices/keep-work-variables-in-registers.md).
- `nop` is a pipeline barrier.

### Learning

- The first time a piece of code runs, it issues on one pipe. From the second
  pass of a loop, the other pipe is used.
- Straight-line code that runs once (init code, a single table pass) never
  pairs.

## Differences from AmigaOS / AROS / 68060

- The PRM ([prm/superscalar.md](prm/superscalar.md)) describes three pipes
  (Anton, Bruno, Cesar).
- Unlike the 68060, the 68080 pairs only after it has seen the code once.

## Do / Don't

- DO judge pairing only on trained (second and later) passes.
- DO write the copy and the operation next to each other (`move.l d0,d1` +
  `add.l d2,d1`): they fuse into one 3-operand instruction.
- DON'T put `nop` in hot code: it is a pipeline barrier.
