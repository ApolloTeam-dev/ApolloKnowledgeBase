---
title: "ApolloOS R10 CopyMem with MOVE16C: smallest code, checked against AKB"
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080, libraries]
applies_to:
  core: "any"
  os: [apolloos-r10]
  mode: [os-friendly]
  board: [any]
tags: [move16c, move16, copymem, code-size, loops, fusing, dbra, predication, alignment, review]
related:
  - core/cpu-68080/coding-guidelines.md
  - core/cpu-68080/prm/integer/move16c.md
  - core/cpu-68080/prm/integer/cmpiw.md
  - core/cpu-68080/prm/instruction-fusing.md
  - core/cpu-68080/branches-and-prediction.md
  - core/best-practices/fewer-and-shorter-instructions.md
  - core/best-practices/code-size-and-placement.md
  - core/best-practices/use-fusable-pairs.md
  - core/best-practices/predicated-bcc-over-one-instruction.md
  - core/best-practices/close-loops-with-dbra.md
  - core/pitfalls/alu-to-ea-bubble.md
sources:
  - "ApolloOS-R10-Dev (github.com/WDrijver/ApolloOS-R10-Dev, private), rom/exec/copymem_.S at e83fa4d, 2026-12-12"
  - "ApolloOS-R10-Dev docs/perf/runs/2026-12-11-core12899-ApolloCopyMeasure.txt (tools/tests/asm/ApolloCopyMeasure.s)"
  - "Review of AI-written copy snippets by WDrijver, Apollo Projects thread, 2026-12-12"
---

## Project

ApolloOS R10 (ApolloOS-R10-Dev), exec `CopyMem`/`CopyMemQuick`. On
2026-12-12 the question was whether MOVE16C (from core 12898) can make the
memory copy routines better. The answer was decided by code size, not only
by cycles. No code was changed yet: the chosen routine waits for a MOVE16C
correctness and speed test on a V4.

## What went well

- The developer's review, not the cycle estimate, found the best routine:
  "optimisation is not only about CPU cycles, but also about reducing code.
  Smaller (loop) code means a much higher chance on cache hits, and if there
  is a cache miss smaller code will reload faster."
- With MOVE16C the whole copy is 6 instructions, 20 bytes (assembled to
  check the bytes): no alignment code, no byte loops.

```asm
; a0 = source, a1 = destination, d0 = length; d1 scratch
        move.l  d0,d1           ; fuses with the lsr (move.l dn,dm + shift)
        lsr.l   #4,d1           ; number of 16-byte blocks
        bra.s   .go
.loop:  move16  (a0)+,(a1)+     ; 68040 form $F620 $9000, no alignment needed
.go:    dbra.l  d1,.loop        ; 32-bit counter in a data register
        dc.w    $04D0,$0411     ; move16c d0,(a0),(a1): the rest, d0 mod 16 bytes
        rts
```

  The current routine is 78 bytes as gas assembles it (68 with every branch
  `.s`): a byte, word and long step to align the destination to 8, a
  `subq.l`/`bne` MOVE16 loop and a byte loop for up to 15 bytes.

- vasm has no MOVE16C mnemonic, so the example writes its words: `move16c d0,(a0),(a1)` is `$04D0 $0411`
  (first word `0000010011` + source EA, extension word Dn in bits 15-12,
  bit 10 set, destination EA in bits 5-0).

## What went wrong

- Two rounds of review were needed before the code followed rules that were
  already in AKB.
- A second variant that aligned the destination with MOVE16C first came out
  at 44 bytes, more than twice the size, for a gain only on large copies
  with a cold cache. The guidelines already say: "Do NOT add more code to
  align pointers for copies smaller 1KB".

## What the AI got wrong

The AI read AKB for the facts about MOVE16C, but wrote the code itself from
68000-68060 habits and did not check it against
`core/cpu-68080/coding-guidelines.md` and `core/best-practices/` before
showing it. Each mistake below was already covered by an AKB file:

| Mistake | What AKB says |
|---|---|
| `moveq #16,d1` + `cmp.l d1,d0`: the 68000-68060 way to save 2 bytes over `cmpi.l`; a dependency chain | `CMPIW.L #16,d0`: 4 bytes, one instruction, no chain (`prm/integer/cmpiw.md`, guidelines coding rule 2, AI rule 2) |
| `bcs.s` guard on the length, a data-dependent branch | a `bcc.s` over one instruction is predicated: clamp `head = min(head, len)` instead of branching around code (`best-practices/predicated-bcc-over-one-instruction.md`) |
| alignment code before a copy loop (both destination stages and a MOVE16C head) | no alignment code below 1 KB; misaligned reads and writes have no penalty (guidelines, "Datacache and memory access") |
| `add.w d1,a0` with d1 just computed by the ALU | ALU-to-EA bubble, half speed (`pitfalls/alu-to-ea-bubble.md`, coding rule 6) |
| `and.w #15,d1` after `neg.l d1`, then `sub.l d1,d0` | a real bug: the high word of d1 stayed set and the length went wrong. A shorter routine has fewer places for such bugs |
| counted cycles only | count bytes too, and use fusable pairs: `move.l d0,d1` + `lsr.l #4,d1` is one operation (`prm/instruction-fusing.md`, `best-practices/use-fusable-pairs.md`) |

The rule that prevents all of these: **check every line of 68080 code
against `coding-guidelines.md`, `core/best-practices/`, `core/pitfalls/` and
the 68080 additions in `prm/integer/` before showing it**, also short
snippets in a chat. Reading AKB for the facts of the task is not the same as
checking the code against it.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| No alignment code below 1 KB; misaligned reads and writes have no penalty | (G) coding guidelines, retrieved 2026-12-04 | any | `core/cpu-68080/coding-guidelines.md` |
| `bcc.s` over one instruction runs as a conditional instruction | (official) PRM | any | `core/cpu-68080/branches-and-prediction.md` |
| `move.l dn,dm` + `lsr.l #im,dm` fuse | (official) PRM | any | `core/cpu-68080/prm/instruction-fusing.md` |
| MOVE16C copies Dn mod 16 bytes, pointers unchanged, no `(An)+`/`-(An)`/Dn operands, from core 12898 | (official) PRM update dec 2026 | Core 12898+ | `core/cpu-68080/prm/integer/move16c.md`; not yet tested on a V4 |
| Sizes 78 / 20 / 44 bytes | (SRC) | any | assembled with GNU as -m68040, MOVE16C and DBRA.L as `.short` |

## Candidates for distillation

- `AGENTS.md` section 2: a DON'T line, "DON'T show or run 68080 code
  before checking every line against `coding-guidelines.md`,
  `core/best-practices/`, `core/pitfalls/` and `prm/integer/`".
- `skills/`: a review step before presenting 68080 code (in `apollo-build`,
  which already runs "before presenting Apollo V4 code", or a new skill),
  as a checklist: fewer instructions, shortest encoding (`MOVIW`, `ADDIW`,
  `CMPIW`), fusable pairs back to back, `dbra`/`dbra.l` loops, no alignment
  code below 1 KB, predicated `bcc.s` instead of guard branches, no
  ALU-to-EA bubbles, and the code size in bytes next to the cycle estimate.
- `core/best-practices/code-size-and-placement.md`: the copy loop above as
  the example of size first, once MOVE16C has passed a test on a V4.
- `core/cpu-68080/prm/integer/move16c.md` or a measured note: MOVE16C
  results (counts 0-15 at every offset, count 0 writes nothing, speed) after
  the V4 test.
