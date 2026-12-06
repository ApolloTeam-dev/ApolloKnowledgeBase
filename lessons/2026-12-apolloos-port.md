---
title: "ApolloOS-Port R1-R15: rebuilding ApolloOS for the V4 with an AI agent"
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured, official, source-code]
measured_on: "Core 12893"
components: [cpu-68080, libraries, devs, datatypes, toolchain, general]
applies_to:
  core: "Core 12870-12893"
  os: [apolloos-r10]
  mode: [os-friendly]
tags: [apolloos, r10, port, aros, rom, hunk, i-cache, code-placement, fpu, ammx, interrupts, cache-clear, remote-testing, benchmarks, workbench, jpeg, core-12893]
related:
  - core/cpu-68080/new-instructions-core-12893.md
  - core/pitfalls/icache-code-placement.md
  - core/pitfalls/bitfield-clobbers-upper-half-of-dn.md
  - core/cpu-68080/ammx-throughput.md
  - core/cpu-68080/prm/integer-unit.md
  - core/cpu-68080/coding-guidelines.md
  - core/cpu-68080/performance-counters.md
  - core/best-practices/close-loops-with-dbra.md
  - os/apolloos-and-amigaos-on-v4.md
sources:
  - "ApolloOS-Port repository (private), ROADMAP.md rows R1-R15 and docs/, 1,468 commits 2026-10-08 to 2026-12-06"
  - "ApolloOS-Port docs/finding-fpu-voluntary-switch.md, finding-irq-ammx-upper.md, finding-coldkick-cache.md, finding-disable-window.md, perf/finding-core12891.md, perf/plan-picture-dt.md"
  - "AROS upstream pull requests #2392, #2393, #2394, #2395, #2398 (merged 2026-11-25 to 2026-12-05) and #2508 (open), github.com/aros-development-team/AROS"
  - "Gunnar (core developer), answers relayed by WDrijver: 2026-12-02 (decoder sheet), 2026-12-04/05 (CLR8/16, MOVE2), 2026-12-06 (ApolloClrMeasure review)"
  - "Measurements on a V4 Unicorn with Core 12893, 2026-12-06: C:DTBlit (JPEG), C:ICacheProbe, C:AmmxOps, C:Isa12889, C:Peep080, ApolloClrMeasure 1.0; they hold for every V4 model (same hardware and core)"
---

## Project

ApolloOS-Port rebuilds ApolloOS from its AROS-derived source tree into a
lean, Apollo-V4-only code base built only with ApolloCrossDev
(GCC-6.50-Dev, vasm, vlink; Amiga HUNK, no AROS toolchain, no
`collect-aros`, no `elf2hunk`). The deliverable is ApolloOS R10.
2026-10-08 to 2026-12-06, 1,468 commits, one developer (WDrijver) with an
AI agent (Claude Code) doing the code, the builds and most V4 tests
remotely. Test machine: a V4, which ran Cores 12856, 12870, 12889, 12891
and, at the end, 12893. Numbers in this lesson are measured on Core 12893
unless the text says otherwise; older results are described without
numbers.

After the port phases (ROM link, startup sets, genmodule, HUNK) the
pre-release steps R1-R15 added: a native dock (R1), 8 languages (R2),
SAGA 32x32x256 pointer (R4), a new source tree (R5), upstream AROS
tracking and fixes (R6), MUI 5 instead of Zune (R7), shared drivers with
AmigaOS (R8), native screens drawn by the CPU (R9), graphics.library
without the HIDD layer (R10), driver clean-up (R11), Zune look work (R12),
performance work on 68080 + SAGA (R13: ROM layout, task switch, PNG,
zlib, JPEG, AHI), ROM hot-code re-curation (R14) and ARexx parity with
AmigaOS 3.2 (R15: conformance suite 318 PASS, 0 FAIL).

## What went well

- **Remote testing on real hardware.** A small daemon on the V4 (shell
  commands, file transfer with SHA-256, task lists, screenshots, mouse and
  keyboard) plus a switchable power plug and a camera let the agent test
  most steps without hands. A new ROM only ran as a trial ROM that falls
  back on the next boot; a boot library only through a trial folder that
  undoes itself unless confirmed after two cold boots.
- **Exactness proofs before speed.** Every optimisation that changes
  output was proven equal first: the AMMX JPEG IDCT against a frozen C
  reference and a 64-weight overflow guard; the AMMX YCbCr->RGB lane
  formulas over every input; the Huffman changes against a 1,251-file
  corpus (1,000 of them damaged) on the Mac and 501 files on the V4.
  Result on Core 12893: the 1920x1080 wallpaper JPEG loads in 1,022-1,037
  ms instead of 2,021-2,040 ms, with the same pixels (M).
- **Instruction rewrites checked on the V4 against the code they
  replace.** workbench.library (disassembled with ira, patched for the
  68080) got 394 distinct rewrites with the new 68080 forms (MOVS, MOVE2,
  CLR8/CLR16, MOVEX, ...). A test program runs each old and new sequence
  from the same 32 random states and compares all registers, the CCR and
  128 KB of memory: all equal on Core 12893 (M). Planted errors were
  caught. The library checks the exact core number at init.
- **Bugs found by measuring, not by reading.** Four exec/kernel bugs
  (below) showed up because a benchmark gave a wrong number or a register
  changed under load.
- **Upstream.** Generic fixes went back to AROS: #2392, #2393, #2394,
  #2395 and #2398 are merged; #2508 (FPU/AMMX registers across `Wait()`)
  is open.

## What went wrong

- **Speed depended on where code and data landed, not on the code.** A
  small graphics call got much slower after an edit to an unrelated file;
  moving library bases in RAM or growing a struct by 2 bytes changed
  benchmark results by several percent. On Core 12893 a probe shows why:
  the I-cache is 32 KB and direct-mapped, and two copies of a 4 KB routine
  32 KB apart take 5.7x the cycles per call of the same copies 16 KB apart
  (M). Fix in R10: a hot-code placement list for the ROM, collision checks
  per profile, and A/B runs in the same boot at more than one placement.
- **Four OS bugs that only a 68080 shows** (all ApolloOS/AROS bugs, fixed
  in R10):
  1. `Wait()` lost a task's FPU and AMMX registers: the m68k kernel saved
     them only on preemption, not on a voluntary switch. FP2-FP7 are
     callee-saved, so compiled code broke after a DOS call. Upstream AROS
     has the same code (PR #2508).
  2. Interrupt code destroyed the upper 32 bits of D0-D7. Bit-field
     instructions extend to 64 bits on the 68080 (official, PRM), the
     interrupt entry saved 32 bits, and VBlank code used `bfextu`.
  3. `CacheClearE`/`CacheClearU` did nothing, so code that was just
     written ran from stale I-cache lines; cold boots (random RAM) hung,
     warm boots passed. It looked like FPGA timing for a week.
  4. Task lists were corrupted by a race in the task switch (resolved by
     porting upstream's m68k scheduler).
- **The test machine's clock chip misled the testing.** When the V4's
  DS3231 read zero, every boot started in 1978 and the network came up
  minutes late, which looked like a broken trial boot.
- **Core changes during the project.** Each new development core changed
  numbers and instruction behaviour: CLR8/CLR16 with `d16(An)` cleared at
  An+$081E on Cores 12889 and 12891 and are correct on 12893. Every
  measurement has to name its core, and code that uses new instructions
  must check the exact core.

## What the AI got wrong

- **Classic Amiga habits on the 68080.**
  - Treated D0-D7 as 32-bit registers in interrupt-adjacent code
    (`movem.l`). On the 68080 they are 64 bits, and bit-field
    instructions change the upper half.
  - Did not question a cache-clear function that did nothing, because on
    classic 68k systems a missing flush rarely shows.
  - Took `Forbid()` plus a short loop as a clean benchmark. Interrupts,
    memory fragmentation and code placement each moved results.
- **Assumed timings instead of measuring them.** Planned an unrolled AMMX
  loop closed with `CMPA`; DBRA was faster. Assumed the JPEG Huffman fast
  path was the bottleneck: a register-only version was not faster, and
  the difference stayed inside the spread from code placement. Rule that
  came out of it: measure first, on the current core, at more than one
  placement.
- **Misread the core developer.**
  - Read Gunnar's guideline "avoid 64Bit AMMX and use 128b AMMX when
    possible" as a ban and proposed dropping AMMX; it is an announcement
    for future cores (WDrijver).
  - When Gunnar asked to "flatten" the measurement code, the agent
    unrolled it. He meant one asm file without C, macros, subroutine
    calls or unrolling, with an explicit size on every branch (`.S`,
    `.S+`) and the 68080 word-immediate forms (`MOVIW.L`, `CMPIW.L`,
    `ADDIW.L`). That file became ApolloClrMeasure 1.0.
- **Remote AmigaDOS traps.** In a remote command line `;` starts a
  comment, so `Copy A B ; Delete C` runs only the Copy, and the remote
  tool's status is not the command's RC. `Run >NIL: prog >file` ignores
  the second redirection: put the redirection in a script and run that.
- **Build-system blind spots.** Makefiles tracked sources, not flags: a
  compiler-flag fix left old objects in place until a clean build in a
  separate directory compared them.
- **New instructions without semantics.** The decoder sheet gives
  encodings only. The agent first assumed the wrong operand order for
  MOVE16 (AMMX): the first EA is the source, the extension's EA-B the
  destination (M). It also assumed every addressing mode works in both
  operands; the core developer's list (G, 2026-12-06) has no `d16(An)`
  destination, and Core 12893 does not reject it: it writes at An and runs
  the displacement word as code.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| JPEG wallpaper 1920x1080: 2,021-2,040 ms with the library before the work, 1,022-1,037 ms after, same pixels | (M) ApolloOS-Port docs/perf/plan-picture-dt.md | Core 12893 | C:DTBlit SUM, the two libraries loaded alternately in one boot, 3 runs each, twice |
| 2 copies of a 4 KB routine 32 KB apart: 5.7x the cycles per call; 16 KB apart: none | (M) [icache-code-placement.md](../core/pitfalls/icache-code-placement.md) | Core 12893 | C:ICacheProbe, interrupts off, minimum of 21, two runs |
| 394 workbench.library rewrites equal to the code they replace | (M) ApolloOS-Port tools/wb080/README.md | Core 12893 | C:Peep080, 32 random states each, registers, CCR, 128 KB memory |
| CLR16 to a 16-byte aligned address ~1.1 cycles per 16 bytes; STORE, MOVE.L pairs, CLR8 2 | (M) [new-instructions-core-12893.md](../core/cpu-68080/new-instructions-core-12893.md) | Core 12893 | ApolloClrMeasure 1.0, minimum of 31, interrupts off, result checked |
| MOVE16 (AMMX): nEA source, EA-B destination; the unsupported `d16(An)` destination writes at An and runs the displacement as code | (M) [new-instructions-core-12893.md](../core/cpu-68080/new-instructions-core-12893.md); (G) supported modes 2026-12-06 | Core 12893 | C:Isa12889 tests 77-101 |
| Bit-field instructions extend to 64 bits | (official) 68080 PRM, integer unit; [bitfield-clobbers-upper-half-of-dn.md](../core/pitfalls/bitfield-clobbers-upper-half-of-dn.md) | any | - |
| `Wait()` did not save FPU/AMMX registers on a voluntary switch | (SRC) arch/m68k-all/exec switch.S; AROS PR #2508 | any | source and fix |
| `CacheClearE`/`CacheClearU` did nothing | (SRC) ApolloOS exec cache functions; ApolloOS-Port docs/finding-coldkick-cache.md | any | source and fix |
| "Avoid 64-bit AMMX" is an announcement, not a ban | (G) coding guidelines rule 7; WDrijver 2026-12-05 | any | - |

## Candidates for distillation

Done with this milestone:

- [new-instructions-core-12893.md](../core/cpu-68080/new-instructions-core-12893.md):
  Core 12893 measurements, MOVE16 (AMMX) with its supported modes, CLR32,
  clearing speed.
- [icache-code-placement.md](../core/pitfalls/icache-code-placement.md):
  code 32 KB apart evicts itself.
- [ammx-throughput.md](../core/cpu-68080/ammx-throughput.md): every AMMX
  kind at the same rate.
- [bitfield-clobbers-upper-half-of-dn.md](../core/pitfalls/bitfield-clobbers-upper-half-of-dn.md):
  interrupt code and the upper halves of D0-D7.

Still open:

- `core/best-practices/measure-new-instructions-flat.md`: Gunnar's form
  for an official measurement (one asm file, no C, macros, calls or
  unrolling, every branch sized, `-no-opt`, word-immediate forms), with
  ApolloClrMeasure as the example, once his check in the FPGA simulator
  is done.
- `guides/remote-v4-testing.md`: trial ROM and trial library with
  automatic fallback, two cold boots, and the remote AmigaDOS traps.

Not for AKB: the `Wait()`, `CacheClear` and task-switch bugs were
ApolloOS bugs, fixed in R10 and sent upstream (CONTRIBUTING section 2).

AKB files that helped: `core/cpu-68080/prm/integer-unit.md` (the 64-bit
bit-field remark explained the interrupt bug),
`core/pitfalls/alu-to-ea-bubble.md`,
`core/best-practices/close-loops-with-dbra.md`,
`core/cpu-68080/performance-counters.md` (CCC, IEP1/IEP2),
`core/cpu-68080/coding-guidelines.md` and the decoder pages. Missing or too
vague: `core/cpu-68080/core-at-a-glance.md` says "few ways" for the
I-cache, but a direct-mapped cache changes how every benchmark must be
run; nothing on the semantics of the new 68080 instructions.
