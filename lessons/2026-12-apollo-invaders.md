---
title: "Apollo Invaders: masked MOVE16 key values, STOREM3 and CLR16 in vasm, measured speed-ups"
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code, official]
measured_on: "Core 12900"
components: [cpu-68080, saga-video-isabelle, toolchain]
applies_to:
  core: "Core 12900"
  os: [apolloos-r10]
  mode: [os-takeover]
  board: [v4-unicorn]
tags: [move16, move16-wm, move16-bm, key-colour, storem3, clr16, moviw, vasm, pmula, ammx, sprites, benchmark]
related:
  - core/cpu-68080/prm/integer/move16cbm-wm.md
  - core/cpu-68080/prm/integer/move16.md
  - core/cpu-68080/prm/ammx/storem3.md
  - core/cpu-68080/decoder/int-0.md
  - core/cpu-68080/coding-guidelines.md
  - core/cpu-68080/new-instructions-core-12893.md
  - core/cpu-68080/memory-bandwidth.md
  - toolchain/vasm-assembler.md
sources:
  - "github.com/WDrijver/ApolloInvaders (private), main 81d8bd0, 2026-12-14: tools/tests/m16mask.s, make bench (src/ApolloInvaders.s, BENCH build), tools/ammx_mnemonics.py, tools/mkkey16.py"
  - "DEV: V4 Unicorn, Core 12900, ApolloOS R10 development build (Kickstart 51.51), 2026-12-14"
  - "vasm 2.0g (vasmm68k_mot of ApolloCrossDev GCC-6.50-Dev), 2026-12-14"
---

## Project

Apollo Invaders, an AsmOne/vasm game for the V4 (68080, SAGA 16-bit and
32-bit screens, AMMX alpha-blended sprites), imported as
WDrijver/ApolloInvaders on 2026-12-14. Work: build with ApolloCrossDev,
test on DEV, then optimise with the newest 68080 instructions. Measurements
are on Core 12900.

## What went well

- A benchmark build (`make bench`) that runs the blitters with the OS
  running (Forbid), times them with `movec ccc` and prints cycles per call
  over the local transport. The game itself disables interrupts, so the
  transport cannot reach it while it runs: a separate bench build is the way
  to measure such a program remotely.
- Measuring first showed where time went. The title loop converted a 24-bit
  picture to 32-bit every frame: 710 000 cycles, 39 % of a 50 Hz frame.
  Converting once and copying with one `MOVE16 (A0)+,(A1)+` stream: 183 000.
- The full-screen copies that already used MOVE16 ran at about 3.9
  bytes/cycle, the cold-copy figure of `memory-bandwidth.md`: no gain left,
  so they were left alone.
- Key-colour sprites: only sprites whose alpha is 0 or 255 everywhere were
  converted (RGB565, key `$F81F`), and a check in the bench build draws every
  frame the old way (PMULA) and the new way (MOVE16.wm) over a random
  background: 0 of 51 200 pixels differ. The tank blit went from 1 800 to
  420 cycles.
- Hand-encoded AMMX (`dc.w`) was turned into mnemonics only where vasm
  produced the same two words: 159 replaced, release binary byte-identical.

## What went wrong

- AKB's MOV16CWM page and the coding guidelines disagree on the key word
  (`$F18F` against `$F81F`). Only a test on the V4 settled it for MOVE16.wm.
- vasm 2.0g has no mnemonic for CLR16 or the masked MOVE16 forms: they stay
  `dc.w` with the AKB words in a comment.
- vasm rejects the STOREM3 syntax AKB gives (`STOREM3 b,#mode,<vea>`).

## What the AI got wrong

- It first counted the program's 68080 features with a grep for mnemonics
  and found "no AMMX", while the source had 159 AMMX instructions as `dc.w`
  words. Search for `dc.w $FE..` (AMMX) and `$4E7A` (MOVEC) too.
- It assumed MOVE16C (count) was a bulk copy; AKB says it moves fewer than
  16 bytes and forbids `(An)+`. Bulk copies stay `MOVE16 (Ax)+,(Ay)+`.
- It nearly took a sprite set for binary alpha from the wrong byte: the
  game keeps two formats (raw RGBA, alpha in byte 3; and pre-processed
  `255-alpha,R,G,B`, alpha in byte 0). Check which format each file has
  before converting.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| `MOVE16.wm (A0)+,(A1)+` (`$0ED8,$D419`) writes 16 bytes and skips each word equal to `$F81F`; `$F18F`, `$0000`, `$FFFF` are written | (M) | Core 12900 | `tools/tests/m16mask.s`: source words `1111 F81F 2222 F18F 3333 0000 FFFF 4444` over `$AAAA`; result `1111 AAAA 2222 F18F 3333 0000 FFFF 4444`; two runs alike |
| `MOVE16.bm (A0)+,(A1)+` (`$0ED8,$C419`) skips each byte equal to `$00` | (M) | Core 12900 | same program, source bytes with zeros at 1, 4, 5, 9, 12 over `$AA`; exactly those stayed `$AA`; two runs |
| The encodings above follow the decoder sheet: word 1 `$0EC0`+nEA (source), word 2 `$D400`/`$C400`+EA-B (destination) | (official) `core/cpu-68080/decoder/int-0.md` | any | applied to `(A0)+`, `(A1)+`; results above |
| vasm 2.0g rejects `storem3 d2,#2,(a1)+` ("illegal operand types"); `storem3 d2,d2,(a1)+` assembles to `$FE19,$2226`: the mode goes in the d-register field as a register number | (SRC) vasm 2.0g | any (assembler) | `vasmm68k_mot -m68080 -Fbin`, compared with the game's `dc.w $FE19,$2226` |
| vasm 2.0g: `clr16 (a0)+` is "unknown mnemonic"; `dbra.l d0,l` gives `$51C8` with an odd displacement (the 32-bit form, as `prm/integer/dbcc-l.md`) | (SRC) vasm 2.0g | any | test assembly |
| vasm 2.0g with `-m68080` already writes `add.l #100,d0` as ADDIW.L (`$06C0 0064`) and `cmp.l #100,d0` as CMPIW.L (`$4E00 0064`), with or without `-opt-speed`; `move.l #1000,d1` stays 6 bytes, `moviw.l` must be written | (SRC) vasm 2.0g | any | listing of a test file |
| Per-frame 24-bit to 32-bit title conversion 710 000 cycles; one-time conversion plus a MOVE16 stream (921 600 bytes) 183 000 | (M) | Core 12900 | `make bench`, 200 calls, cycles by `movec ccc` under Forbid, two runs within 1 % |
| A 40x32 tank: PMULA alpha blit (UNPACK1632, 2x PMULA, PACK3216 per 4 pixels) 1 800 cycles; 5x MOVE16.wm per row on the RGB565 key-colour version 420; pixel-identical | (M) | Core 12900 | `make bench`; check over 40 frames on a random background, 0 of 51 200 pixels differ |

## Candidates for distillation

- `core/cpu-68080/prm/integer/move16cbm-wm.md`: the skipped word is `$F81F`
  for MOVE16.wm (measured); check whether MOV16CWM (count form) uses the
  same key and correct the `$F18F` there, or say it differs.
- A new `core/cpu-68080/new-instructions-*.md` section or
  `core/best-practices/key-colour-sprites.md`: MOVE16.wm/.bm encodings and
  keys, the binary-alpha test before converting, and the old-against-new
  pixel check.
- `core/cpu-68080/prm/ammx/storem3.md` and
  `toolchain/pitfalls/vasm-68080-encoding-issues.md`: vasm's STOREM3 syntax
  (mode as a register number); vasm has no CLR16 / masked MOVE16 mnemonics.
- `toolchain/vasm-assembler.md`: vasm already emits ADDIW.L / CMPIW.L for
  ADD.L / CMP.L #imm; MOVIW.L has to be written.
