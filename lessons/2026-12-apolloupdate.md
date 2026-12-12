---
title: ApolloUpdate, an OS-friendly MUI tool for ApolloOS and AmigaOS
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [source-code]
components: [libraries, commands, toolchain]
applies_to:
  core: "any"
  os: [apolloos-r10, amigaos-3.2]
  mode: [os-friendly]
tags: [mui, amiga-lib, sprintf, requester, assigns, startup-sequence, pr_windowptr, lock]
sources:
  - "ApolloUpdate (github.com/ApolloTeam-dev/ApolloUpdate, private), AGENTS.md section 'AmigaOS / toolchain pitfalls', main 8653a79 (0.126, 2026-12-10)"
---

## Project

ApolloUpdate: the MUI client that installs and updates software, cores and
ROMs from the ApolloSoftware libraries, on ApolloOS, AmigaOS 3.1-3.2.x and
OtherOS. Releases 0.101 to 0.126, November to December 2026.

## What went well

- One `make release` routine (version bump, build, tests, both commits,
  workflow and web check) took releases 0.107 to 0.126 out.
- The plain-C parts (repo, table, startup-script merge) are host-tested
  against the live trees (`make hosttest`).

## What went wrong

- Small AmigaOS API conventions, each found only on a real machine (below).

## What the AI got wrong

- Expected amiga.lib `sprintf` to return the number of characters, as in
  ISO C. It returns no count.
- Expected `MUI_Request` button numbers to run 0, 1, 2 from the left. They
  run 1, 2, ... from the left, and the rightmost button is 0.
- Assumed ENV: and T: always exist. Started without a Startup-Sequence
  they do not, and the first access opens a "Please insert volume ENV"
  requester.
- Checked for files with a plain `Lock()`, which opens a requester when the
  volume is missing.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| amiga.lib `sprintf` returns no count; print with `%ld` and `(LONG)` casts | (SRC) ApolloUpdate AGENTS.md, 0.126 | any | found while building on V4 |
| `MUI_Request` buttons: 1, 2, ... from the left, rightmost = 0 | (SRC) ApolloUpdate gui.c / AGENTS.md | any | V4 hand test |
| No ENV:, T: etc. without a Startup-Sequence; make the assigns first | (SRC) ApolloUpdate update.c `Update_SystemAssigns()` | any | V4 hand test |
| `pr_WindowPtr = -1` around a `Lock` that may fail keeps it quiet | (SRC) ApolloUpdate AGENTS.md | any | V4 hand test |

## Candidates for distillation

- `os/pitfalls/`: one page each for the `MUI_Request` button numbering and
  the missing ENV:/T: without a Startup-Sequence.
- `toolchain/pitfalls/`: amiga.lib `sprintf` returns no count.
- `os/best-practices/`: quiet file checks with `pr_WindowPtr = -1`.
