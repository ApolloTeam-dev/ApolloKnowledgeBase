---
title: icon.library (PeterK TC020) decodes TrueColor icons on every draw, and the OpenWin.rexx benchmark
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, other]
measured_on: "Core 12870"
components: [libraries, general]
applies_to:
  core: "any"
  os: [any]
  mode: [os-friendly]
  board: [v4-standalone]
tags: [icon.library, peterk, truecolor, png-icons, workbench, benchmark, openwin, arexx, performance]
related:
  - guides/testing-on-v4-hardware.md
  - core/cpu-68080/performance-counters.md
sources:
  - "IconLib 46.4 by Peter Keunecke, Aminet util/libs/IconLib_46.4 (IconLib.guide, ThirdParty/Benchmark/OpenWin.rexx V1.8 by Daxb and tomsmart1)"
  - "Peter Keunecke, mail to WDrijver, 2026-12-04 (HoldTCbuffer1, no cache for repeated images, Build #605)"
  - "ApolloOS-Port project, docs/perf/plan-wb-redraw.md and test/tools/IconBench.c (WDrijver, 2026-11-28 to 2026-12-04)"
---

## Summary

Peter Keunecke's icon.library (the TC020 TrueColor build, 51.4, used by
ApolloOS and most AmigaOS setups on the V4) decodes the PNG/OS4 image of a
TrueColor icon again on every normal-state draw. On a V4 that is about
3 ms per icon, the largest part of opening a Workbench drawer.
`OpenWin.rexx`, shipped with the library, is a good, repeatable benchmark
for it.

**Provisional:** the drawing costs and benchmark results below were
measured on Core 12870, not on the latest development core (`current_core`
in `tools/schema.json`). They are not an official AKB finding until they
are measured again on that core (CONTRIBUTING.md section 4,
"Measurements").

## Details

**Per-draw cost** (C:IconBench: GetDiskObject + LayoutIconA once, then
DrawIconStateA 50 times into one window, best call, timed with the 68080
clock counter; Core 12870, 1280x720 32-bit RTG, icon.library #602
and #605):

| Icon | IDS_NORMAL | IDS_SELECTED |
|---|---|---|
| SYS:Prefs (drawer, PNG) | 3.1-3.2 ms | 0.60-0.65 ms |
| SYS:Devs (drawer, PNG) | 3.5 ms | 0.61-0.66 ms |
| SYS:Tools (drawer, PNG) | 3.4 ms | 0.65-0.71 ms |

- A sampling profile puts ~80 % of a normal draw inside icon.library:
  zlib inflate, the PNG Paeth unfilter (byte by byte) and the alpha blend.
- On an 8-bit RTG or PAL screen both states cost 3-4.5 ms.
- By design (Peter Keunecke): the decoded ARGB image is not kept, to save
  memory; an icon is usually drawn once per window.
- **HoldTCbuffer1** (a 108-byte command in the archive's `C/`; it calls
  `IconControlA(NULL, ...)` with a private tag) keeps the first image per
  window for scrolling, resizing and dragging, freed on CloseWindow;
  TrueColor builds on RTG only. It changed neither IconBench's repeated
  draws (3.16 vs 3.14 ms) nor OpenWin.rexx (0.349 vs 0.350 s).
- There is no cache for repeated images (def_drawer and other default
  icons are decoded once per icon).

**OpenWin.rexx** (archive `ThirdParty/Benchmark/`, V1.8): opens and
closes a drawer through the Workbench ARexx port (`WINDOW <dir> OPEN`,
`CLOSE`) until at least 10 passes and 10 s, three complete runs, and prints
the average seconds per open. It measures what a user sees: directory
scan, icon loading and decoding, layout and window drawing.

- Result on the V4 (Core 12870, 32-bit RTG, AmigaOS 3.9 Workbench,
  48 TrueColor icons in a RAM: drawer): **0.348-0.350 s per open** with
  #602 and #605; the three runs differ by under 0.5 %.
- It asks for the drawer with `RequestFile` and stores the choice in
  `ENVARC:OpenWin_dir`. For a run from another computer, replace the
  `RequestFile` line with a drawer taken from the arguments.
- The drawer needs a `.info` and no spaces in its path. Choose 50+
  visible icons. Run it after a clean boot.

## Differences from AmigaOS / AROS / 68060

- The icon decoding is CPU work in icon.library; faster graphics in the
  OS do not reduce it. On the 68080 a selected-state draw is ~5x cheaper
  than a normal one only because the selected image stays decoded.
- **ApolloOS R10 development builds** (RexxMast = Regina): the unchanged
  script stops at line 31, `SIGNAL ON BREAK_C`, with error 25.3
  ("Invalid sub-keyword"). ARexx's BREAK_C/D/E/F conditions are missing
  in Regina. It runs on AmigaOS ARexx; on ApolloOS it is a bug to fix in
  ApolloOS.

## Do / Don't

- DO measure Workbench drawer speed with OpenWin.rexx; it is repeatable
  to well under 1 % on a V4.
- DO count on ~3 ms per TrueColor icon per draw when you estimate a
  window's redraw time (provisional, Core 12870).
- DON'T expect HoldTCbuffer1 to speed up drawer opening; it only helps
  redraws of an open window.
- DON'T compare OpenWin.rexx results across different drawers or icon
  sets: the time is almost all icon decoding.
