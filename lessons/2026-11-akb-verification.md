---
title: Automated verification of the knowledge base, and the first V4 test runs
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [source-code]
components: [toolchain, cpu-68080, hardware, general]
applies_to:
  core: "any"
  os: [any]
  board: [v4-unicorn]
tags: [verification, ci, kb-expect, vasm, gcc, hardware-test, serial, ash, acp, ccc]
related:
  - toolchain/compiler-variants.md
  - toolchain/pitfalls/float-settings-mismatch.md
  - toolchain/pitfalls/vasm-68080-encoding-issues.md
  - core/cpu-68080/caches-and-memory.md
  - core/cpu-68080/performance-counters.md
  - core/saga-registers/system.md
  - guides/benchmark-method.md
sources:
  - "ApolloTeam-dev/ApolloKnowledgeBase pull requests #32 to #41 (2026-11-08 to 2026-11-09)"
  - "WDrijver/ApolloCrossDev pull request #24 (README opcode list)"
  - "WDrijver: ApolloControl CO prints the core number (2026-11-09)"
distilled_into:
  - guides/testing-on-v4-hardware.md
  - toolchain/vasm-assembler.md
  - toolchain/c-compiler-options.md
  - toolchain/pitfalls/float-settings-mismatch.md
  - core/cpu-68080/performance-counters.md
---

## Project

Step 3 of the knowledge base plan: automated verification of the
knowledge base itself. Done by Claude (AI) with WDrijver, 2026-11-08 to
2026-11-09, in ApolloKnowledgeBase pull requests #32 to #41.

1. `kb:expect` checks: CI compiles code blocks with ApolloCrossDev and
   checks the emitted assembly or bytes.
2. Fact cross-checks: every SAGA address must be documented, and every
   `asm` block must assemble.
3. Tests on V4 hardware with `tools/v4/v4test.py`: build with ApolloCrossDev,
   copy with `acp`, run with `ash`, collect output, serial log, screenshot or
   video, and power-cycle a hung V4.

## What went well

- The CI checks found real errors in reviewed files at once: the `$DFF300`
  Maggie counters were used in the knowledge base but missing from the SAGA
  register documentation.
- `kb:expect` checks catch a stale compiler: a GCC-6.50-Dev built before a
  fix fails the check of that fix.
- The remote test loop from the ApolloOS-Port project worked for the
  knowledge base with few changes.

## What went wrong

- The local GCC-6.50-Dev was older than the fixes the checks test. The
  checks failed locally until it was reinstalled. `find-acd.sh` now reports
  an install older than its script.
- CI failed twice on GitHub 502/504 errors in `check_owners.py`; it retries
  now.
- A CI run after an ApolloCrossDev update rebuilds the toolchain from
  scratch, which takes more than 30 minutes.

## What the AI got wrong

- **Soft-float links without `-lm`.** The AI built a `-m68080` (soft-float)
  variant without `-lm`; the link failed on `__mulsf3`. libnix keeps the
  soft-float routines in `libm`.
- **vasm and `moviw.l #$8123`.** The AI wrote the PRM's example literally;
  vasm warns "using signed operand as unsigned" and wants `#-32477`.
- **Looking for the core number in registers.** The AI looked for the core
  number in the SAGA registers; `$DFF3EA` is undocumented. `ApolloControl CO`
  prints it.
- **A `kb:expect` check that tests nothing.** The first `-mrtd` check called
  a function in the same file; GCC inlined it, so no call was left to
  test. The called function must be external.
- **Tools that hang.** The first ffmpeg recording from the HDMI capture
  hung, and without a timeout nothing stopped it. Every remote command (ash,
  acp, ffmpeg) needs a timeout and stdin from `/dev/null`.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Soft-float routines are in libnix `libm`; `-m68080` with or without `-m68881` links the base multilib `.` | (SRC) | any | `m68k-amigaos-nm` over the libraries; `gcc -print-multi-directory` |

## Candidates for distillation

- **New `guides/testing-on-v4-hardware.md`:** the remote test loop:
  - `ash`/`acp` with timeouts;
  - `ApolloControl CO` for the core number;
  - serial output through the Paula UART;
  - HDMI capture with ffmpeg;
  - power cycling.
- **Update `toolchain/vasm-assembler.md` or
  `toolchain/pitfalls/vasm-68080-encoding-issues.md`:** immediates above
  `$7FFF` for `moviw.l` and other sign-extended word immediates must be
  written as negative values.
- **Update `toolchain/c-compiler-options.md`:** the multilib that
  `-m68080` links, and `-lm` for soft-float.
- **Update `float-settings-mismatch.md` (done in PR #41):** `-lm`.
