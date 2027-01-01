# AGENTS.md: ApolloKnowledgeBase

You are working with ApolloKnowledgeBase, the curated knowledge base for
software development on the Apollo V4 platform. Read this file first. It tells
you what the platform is, what you probably assume wrongly, and which files to
read for your task.

When this knowledge base is used from a code repository, that repository's
own AGENTS.md states where the knowledge base is located. All paths below are
relative to the knowledge base root.

---

## 1. The platform in brief

- **Apollo V4**: hardware platform built around the **68080** CPU, a successor
  of the Motorola 68000 family, with the **AMMX** SIMD extension.
- **SAGA chipset**: `saga-video-isabelle` (video), `saga-audio-arne` (audio),
  `saga-dma-anni` (DMA), `saga-3d-maggie` (3D).
- **V4 models**: V4 Standalone (SA), V4 UniCorn (UNI, A6000), V4 IceDrake
  (ICE), V4 Manticore (MC) and V4 Firebird (FB). They share the FPGA core
  (68080 and SAGA) but differ as boards. A core number has exactly the same
  features and architecture on every model; the boards differ only in small
  physical properties (for example, the V4 IceDrake has no second SPI
  port). The project's own AGENTS.md states the target model(s), if it
  depends on one.
- **Target OS**: Apollo V4 software runs on one or more of **ApolloOS R10**
  (fork of AROS, optimized for Apollo V4), **AmigaOS 3.9** and
  **AmigaOS 3.2**. The project's own AGENTS.md states which. Hardware
  knowledge applies whatever the OS.
- **Execution mode**: the project's AGENTS.md also states one of two modes.
  - `os-friendly`: use OS calls where available. Direct SAGA access only at
    the developer's discretion and responsibility.
  - `os-takeover`: `Forbid()` multitasking, use only basic OS calls
    (`AllocMem()`/`FreeMem()`, `Open()`/`Close()`), program the 68080 and
    SAGA directly (except Maggie, see section 2), and restore multitasking
    and the Workbench screen on exit. Typical for games and demos.
- **ApolloCrossDev**: the one and only toolchain
  (github.com/WDrijver/ApolloCrossDev).

### One core: the current one

The covered cores are in `tools/cores.json`: at most one official release and
one test release (alpha or beta).

<!-- cores: written by tools/newcore.py -->
The latest test release is **Core 13083 (beta)**.
There is **no official core release yet**.
This knowledge base describes that core and no other.
<!-- /cores -->

An alpha is a test release for the Apollo team; a beta is a test release for
external testers. The knowledge base covers the latest official release and the
latest alpha or beta, and nothing else (WDrijver, 2026-12-27).

- The 128-bit design that started with Core 12969 removed instructions
  that older documents, older code and your training data still use, such as
  the AMMX instructions LOAD, STORE, PCMPcc, PMIN, PMAX, VPERM,
  BFLY and MINTERM. An instruction that is not in
  `core/cpu-68080/decoder/` does not exist, even when vasm accepts it or
  other code uses it.
- Name the core and its level when an answer depends on it: "on Core 13083 (beta)".
- **Confirmed or not:** `applies_to.core` in a file's frontmatter is `official`,
  `alpha-beta` or `both` when the content was confirmed on that core. A file
  under `core/` with anything else there (`any`, `Core 12841+`, a range) comes
  from before the 128-bit design and is **not confirmed yet**. Say so when
  you use it. When it disagrees with `core/cpu-68080/decoder/` or
  `core/cpu-68080/coding-guidelines.md`, those two are right.
- **An instruction test fails on a new core: check the test first.** Get
  Gunnar's newest decoder sheet
  (<http://www.apollo-core.com/ALPHA/decoder_cpu.ods>) and compare every bit
  of every word in the test with it, in the sheet itself. Only when they are
  equal, report a core fault. That the test passed on an earlier core proves
  nothing: a new core can drop an old form (WDrijver, 2026-12-31).
- A question about any other core: say that the knowledge base does not
  support that core. Don't reconstruct an answer.
- DON'T use this repository's git history, old branches or an archive of
  removed pages as a source. What was removed is wrong for the current core.
- A project's copy of the knowledge base (the submodule) can be old. At the
  start of a session, compare it with `origin/main` and offer to update it.

---

## 2. Your knowledge is probably wrong here

Your training data covers classic AmigaOS and the 68000–68060 well. Your
AmigaOS API knowledge is mostly right on Apollo V4. Your hardware and
compiler knowledge is where you will make confident mistakes.

- DON'T assume 68060 behavior, timing or instruction availability applies to
  the 68080. Check `core/cpu-68080/`.
- DON'T assume classic Amiga chipset behavior applies to SAGA. Check the
  relevant `core/saga-*` folder.
- DON'T assume generic m68k GCC or vasm behavior. ApolloCrossDev is a patched
  GCC 6.5 with 68080 support. Check `toolchain/`.
- DON'T write generic 68k code when an Apollo-specific technique exists. Check
  `core/best-practices/` before writing performance-relevant code.
- DON'T use OS functions that are missing in one of the project's target
  operating systems. Check `os/apolloos-and-amigaos-on-v4.md`.
- DON'T access SAGA registers directly in an `os-friendly` project unless the
  developer asks for it. When you do, say so.
- DON'T program the Maggie (3D) registers in any project or execution mode,
  `os-takeover` included: use maggie.library (`os/libraries/maggie-library.md`).
  The registers can change in any future core; only the library follows
  them. If the developer asks for direct Maggie access, explain this rule
  and use maggie.library instead.
- DON'T program the PIP registers in a program: always use a library (Gunnar,
  coding guidelines; `core/best-practices/prefer-library-calls-for-saga-chips.md`).
- DON'T call OS functions beyond the basic set in an `os-takeover` project,
  and DON'T leave the machine without restoring multitasking and the
  Workbench screen. Check `os/os-takeover.md`.
- DON'T assume a connector, header or memory layout is the same on every V4
  model. Check `hardware/v4-generic/` and the model's folder in `hardware/`.
- DON'T invent register addresses, bit meanings, function signatures or
  compiler flags. If it is not in the knowledge base or in source code you
  have read, say that you don't know.

### AmigaOS is the reference when something fails on ApolloOS

When a program fails under ApolloOS on a V4, first find out whether it works
under AmigaOS 3.x on a V4: same program, same version, same settings. Ask the
user if you can't test it yourself.

If it works under AmigaOS, work from the hypothesis that **ApolloOS (or its
ROM) is incompatible**, and look for the difference there: exec, the
libraries and devices, drivers, the ROM, startup scripts. Do NOT:

- change the program's settings, tooltypes or options to make it pass;
- switch to an older or newer version of the program;
- slow the CPU or switch off caches as the fix;
- write a workaround in the program or in this knowledge base.

Such steps may help to narrow the cause down, but they are never the fix.
The fix goes into ApolloOS, and the AmigaOS behaviour is the specification.

Example: a WHDLoad game runs under AmigaOS with the latest WHDLoad, but
crashes under ApolloOS with that version and runs with an older one. The
question is what ApolloOS does differently from AmigaOS that the newer
WHDLoad relies on, not which WHDLoad version or option to ship.

---

## 3. What to read for your task

The knowledge base has four pillars: `core/` (68080 and SAGA), `hardware/`
(the V4 boards), `os/` (ApolloOS and AmigaOS on V4) and `toolchain/`
(ApolloCrossDev). Each has its
own `best-practices/` and `pitfalls/` subfolders. Read only what your task
needs, and always check the `best-practices/` and `pitfalls/` of every pillar
you read.

| Task | Read |
|---|---|
| Any task | This file, `os/apolloos-and-amigaos-on-v4.md`, `os/best-practices/`, `os/pitfalls/` |
| Target OS is ApolloOS only, or working on ApolloOS itself (ApolloOS.R10) | `os/apolloos-specific-on-v4.md`, `os/` subfolders |
| Execution mode is `os-takeover` (games, demos) | `os/os-takeover.md`, `core/` |
| Writing code at all | `conventions/`, `toolchain/` |
| CPU-heavy or assembly code | `core/cpu-68080/coding-guidelines.md` first (the core developer's own rules), then `core/cpu-68080/`, `core/best-practices/`, `core/pitfalls/` |
| Graphics, screens, video modes | `core/saga-video-isabelle/`, `core/saga-registers/` |
| Sound | `core/saga-audio-arne/`, `core/saga-registers/` |
| Memory transfers, DMA | `core/saga-dma-anni/` |
| SAGA input, board ID, other SAGA registers | `core/saga-registers/` |
| 3D | `os/libraries/maggie-library.md` (programs use maggie.library only), `core/saga-3d-maggie/` |
| Board connectors, headers, memory, model differences | `hardware/v4-generic/`, the model's folder in `hardware/` |
| Using or changing an ApolloOS library | `os/libraries/` |
| Device drivers | `os/devs/`, plus the `core/` or `hardware/` folder of the hardware involved |
| Filesystems | `os/filesys/` |
| Shell commands | `os/commands/` |
| Datatypes | `os/datatypes/` |
| Build problems, compiler flags, optimization settings | `toolchain/`, `toolchain/best-practices/`, `toolchain/pitfalls/` |
| A task with a matching how-to | `guides/` |
| Looking for working code to start from | `examples/` |
| Starting a project, building, writing a lesson | the matching skill, section 9 |

Follow `related:` links in a file's frontmatter when they are relevant to the
task.

DON'T read `lessons/`, except to write a new lesson or to distill one. It
holds only lessons that wait to be distilled; they are not checked.

---

## 4. How to interpret file metadata

Every file starts with YAML frontmatter (full spec in `CONTRIBUTING.md`).

- **status**
  - `verified`: tested on real hardware. Trust it.
  - `reviewed`: checked by its owner. Trust it, but verify critical details
    when possible.
  - `draft`: unreviewed. Use with caution and tell the user when your answer
    depends on a draft.
  - `deprecated`: do not use. Follow `superseded_by`.
- **applies_to**: check that `core` is confirmed (section 1; `any` outside
  `core/` means that the content does not depend on the core), that `os` is
  `any` or covers every target OS of the project, and that `mode` and
  `board` (if present) include the project's execution mode and V4 model. If
  not, or the target is unknown, say so.
- **basis** and the tags after facts tell where a fact comes from: **(G)**
  the core developer, **(M)** measured on V4 hardware, **(official)** official
  Apollo documentation such as the 68080 PRM, **(SRC)** source code.
- **Measurements** carry their core (`measured_on`, or `(M, Core NNNNN)`).
  Measured on a core in `tools/cores.json`: an official finding. An older
  one is provisional. When your answer relies on a
  provisional measurement, warn that it was measured on that older core and
  is not an official AKB finding, and offer to measure it again on
  the current core.
- **origin**
  - `official`: converted from official Apollo documentation. Authoritative,
    but conversion errors are possible while the status is `draft`.
  - `ai-assisted`: drafted by an AI. Treat like `draft` unless the status
    says otherwise.
- **generated_from**: the file is generated from an original document in
  `sources/official/`. Never edit it. Propose the change to the maintainers
  as a change to the original document.

When two facts contradict each other, decide in this order, and always tell
the user about the conflict:

1. The source rank: (G) core developer, then (M) measured, then (official)
   documentation, then (SRC) source code, then anything else.
2. The newer core.
3. The higher status, then the more recent `last_verified`.

So a measured fact in a pitfall beats the 68080 PRM, even when the PRM file
has a higher status.

---

## 5. When the knowledge base is silent

1. Say clearly that the knowledge base does not cover it.
2. If available, read the actual source code (ApolloOS repository,
   ApolloCrossDev repository) and say that your answer is based on it.
3. Propose a new knowledge base file or addition so the gap gets closed.

If something works on AmigaOS but fails on ApolloOS, that is an ApolloOS bug.
Propose an issue for github.com/ApolloTeam-dev/ApolloOS.R10, not a pitfall or
workaround in the knowledge base. Section 2 explains how to debug it.

---

## 6. Writing code

- **This section applies to all code that runs on an Apollo V4**, whatever
  it is for: products, and equally test programs, reproducers, benchmarks,
  probes, diagnostics, one-off scripts and code written for internal use,
  for a bug report or for the core developer. There is no "quick test"
  exception. The core developer reads code against his rules: code that
  breaks them hides the finding, and a measurement or reproducer built that
  way may measure the code instead of the core.
- Apply the relevant best practices and avoid all relevant pitfalls of each
  pillar. For 68080 code that includes the coding guidelines
  (`core/cpu-68080/coding-guidelines.md`), for example the loop form of rule
  4 (counter in a data register, `bra.s` to a `dbra`/`dbra.l` at the end),
  and the core developer's answers of 2026-12-11: pointers and indexes in
  address registers, work variables in data registers and never in memory
  (`core/best-practices/pointers-and-indexes-in-address-registers.md`,
  `core/best-practices/keep-work-variables-in-registers.md`).
- No tables in memory for what instructions can compute, and as few
  instructions as possible (the core developer's rule of 2026-12-26,
  `core/best-practices/compute-without-tables.md`). Sane judgement applies
  to functions that are costly in hardware too: a SIN table makes sense.
  When code seems to need any other table, or comes out longer than the
  code it replaces, raise a **RED FLAG**: tell the user which routine,
  which table and why, instead of adding the table quietly.
- Check the code against them before you run it on a V4 or share it, not
  after someone asks. If a rule cannot be followed (the point of a
  reproducer is a plain 68000 form, say), state it in the code and when
  you share it.
- Build with ApolloCrossDev as described in `toolchain/` (step by step: the
  apollo-build skill, section 9), and fix all errors and warnings before
  presenting code.
- In pull request descriptions, list the knowledge base files you relied on.
  This shows reviewers where wrong code came from if the knowledge base itself
  was wrong.

### Before you ask the core developer

The core developer's time is scarce. Before a question, a wish, a code
example or a picture goes to them (WDrijver, 2027-01-01):

1. **Read first.** Look up every point in
   `core/cpu-68080/coding-guidelines.md`, `core/cpu-68080/prm/` and
   `core/cpu-68080/decoder/`. What is explained there is not a question: a
   documented wait, for example, is ours to avoid.
2. **Best code first.** Write and measure the best code that is possible
   today: new instructions such as MOVE2, one branch in place of several, no
   results used for an address right after they were made. DON'T show compiler
   output as the example.
3. **One request at a time.** Say in one sentence what it does. Describe the
   data: what each register and field holds, with real values. Show the code
   now and with the change, and the measured gain in the whole program.
4. **DON'T ask for what our own code can solve.**

---

## 7. Writing to the knowledge base

- Follow `CONTRIBUTING.md` exactly: folder, file name, frontmatter, template.
- Always set `origin: ai-assisted` and `status: draft`. Exception: during
  document intake by a maintainer, set `origin: official` as described in
  `CONTRIBUTING.md` section 11.
- Never edit a file that has `generated_from` in its frontmatter.
- Keep one measurement per fact: a measurement on a newer core replaces the
  older one, never sits beside it. Record the core in `measured_on` (the
  oldest in the file) or as `(M, Core NNNNN)` (`CONTRIBUTING.md` section 4,
  "Measurements").
- Set `owner` to the person who asked you to make the change, unless they
  name someone else.
- Never change the `status` of an existing file. Status changes are human
  decisions.
- Information that is wrong for the current core is removed, not kept or
  deprecated (`CONTRIBUTING.md` section 9). Remove pages only in a pull
  request for that purpose.
- All changes go through a pull request.

---

## 8. Lessons: give back what the project learned

Offer the developer a lesson when:

- they say a project, a release or a milestone is done, or ask for a summary;
- you find that an assumption from section 2 was wrong (offer it right away,
  while the details are fresh).

Then:

1. Draft `lessons/YYYY-MM-project-name.md` from
   `templates/files/lesson.md`. Be specific and honest about what you got
   wrong, especially wrong assumptions from section 2. Give the evidence
   (source tag, core, method) for every measured claim.
2. Show the draft to the developer. Submit nothing without their approval.
3. Submit it as described in `CONTRIBUTING.md` section 7: preferably as a
   pull request from the knowledge base clone (the `ApolloKnowledgeBase/`
   submodule), on a branch `lesson/YYYY-MM-project-name`; otherwise give the
   developer the text for the "Submit a lesson" issue form.
4. Return the submodule to the commit the project uses afterwards.

The akb-lesson skill (section 9) has these steps in detail.

---

## 9. Skills: step-by-step procedures

`skills/` holds procedures for recurring tasks, in the open Agent Skills
format: one folder per skill with a `SKILL.md`. Each one points to the
knowledge base files it needs instead of repeating them.

| Skill | Use it when |
|---|---|
| `skills/apollo-new-project/` | the user starts a new Apollo V4 project (also from the "Start Apollo V4 Project" prompt on apolloknowledgebase.com), or wants a folder of Apollo code set up for AI-assisted work |
| `skills/apollo-build/` | Apollo V4 code is compiled, linked or assembled, flags come up, a build fails, or before presenting code |
| `skills/akb-lesson/` | a project, release or milestone is done, the user asks for a summary, or an assumption from section 2 turned out wrong |

If your agent loads skills by itself (Claude Code with the `akb` plugin,
or an agent whose skills folder links to this `skills/` folder), it picks
them up from their descriptions. If it doesn't, read
`skills/<name>/SKILL.md` when the task matches the table above, and follow
it. Paths in a SKILL.md are relative to its own folder or, when marked
`KB`, to the knowledge base root.

Claude Code users install the skills once with
`/plugin marketplace add ApolloTeam-dev/ApolloKnowledgeBase` and
`/plugin install akb@apolloknowledgebase`; they are then called as
`/akb:apollo-build` and so on.
