---
title: Architecture before AMMX — do not accelerate work that should not exist
type: lesson
owner: paulthetall
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080, saga-video-isabelle, general]
applies_to:
  core: "any"
  os: [any]
  mode: [any]
  board: [any]
tags: [ammx, architecture, ai-pitfall, rendering, zero-copy, storem, move16]
related: [lessons/2026-11-f1spirit-ammx-ea.md]
---

## Project
Cross-project review of Apollo V4 game ports (f1spirit, LBA1, west-v4),
December 2026, triggered by core developer feedback (BigGun) on the
f1spirit AMMX helper routines and on proposed sprite-masking approaches.

## What went wrong
1. The f1spirit port contained AMMX-accelerated copy routines
   (`ammx_copy32_perm`, `ammx_scale2x32_perm`) whose sole purpose was
   converting pixel channel order after rendering and upscaling 320x240
   to 640x480 in software. Both copies should never exist:
   - use a hardware lowres mode instead of software scaling,
   - render in the display's native byte order from the start,
   - present by flipping the bitplane pointer — zero copy.
   The AMMX code accelerated self-inflicted work.
2. When discussing future AMMX use, the AI proposed `pand`/`por` sprite
   masking — the generic x86-SIMD idiom (load background + AND + OR +
   store, four operations). BigGun corrected this: the 68080 has the
   STOREM family. `STOREM3` is documented in the PRM as a "specialized
   memory write to perform fast graphical cookie cut" — one masked store,
   no background read. Purpose-built for exactly this task.
3. Even for the copy itself, AMMX was the wrong tool: `move16 (an)+,(am)+`
   (68040+, hence also on 68080) moves 16 bytes per single instruction
   memory-to-memory, while the AMMX load/store pair moves only 8 bytes per
   two instructions. The CPU's plain copy instruction beats the SIMD
   approach for pure copies outright.

## What the AI got wrong
- Reached for instruction-level acceleration before questioning whether
  the work itself should exist. Optimized the copy instead of eliminating it.
- Treated pixel-format conversion as an inherent cost instead of a design
  error: the renderer can write the display's native channel order directly.
- Treated upscaling as a CPU task instead of a display-mode choice: SAGA
  has native lowres modes.
- Reached for generic SIMD idioms from other architectures instead of
  learning the platform's purpose-built instructions first. The 68080 PRM
  documents the STOREM family; the KB carries it in `core/cpu-68080/prm/ammx/`.
- Assumed SIMD always beats scalar CPU instructions. For pure memory copies
  `move16` is wider and cheaper than any AMMX load/store combination.

## Evidence
| Claim | Source | Core | Method |
|---|---|---|---|
| Conversion/upscale copies are avoidable; correct presentation is a pointer flip | (G) BigGun, Dec 2026 | any | core developer feedback on published port |
| MOVE/masked-store instructions are the optimal sprite-mask primitive, much better than AND/OR | (G) BigGun, Dec 2026 | any | core developer feedback |
| `move16` is the right primitive for pure copies | (G) BigGun, Dec 2026 | any | core developer feedback |
| STOREM3 is a purpose-built "fast graphical cookie cut" masked store | (official) 68080 PRM, `core/cpu-68080/prm/ammx/storem3.md` | any | documentation |

## Candidates for distillation
- pitfalls/ entry: "Accelerating self-inflicted work — check whether a copy
  or conversion should exist at all before optimizing it (applies to AMMX
  especially)."
- pitfalls/ entry: "SIMD is not automatically faster than CPU instructions —
  `move16` beats AMMX load/store for pure copies."
- best-practices/ entry: "Present framebuffers zero-copy: native byte order,
  native hardware mode, flip the bitplane pointer."
- best-practices/ entry or cpu-68080 cross-reference: "Sprite masking =
  STOREM/STOREM3 masked stores, not pand/por background blending. Check the
  PRM for purpose-built instructions before applying generic SIMD idioms."
