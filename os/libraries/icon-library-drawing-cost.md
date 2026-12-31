---
title: icon.library (PeterK TC020) decodes TrueColor icons on every draw, and the OpenWin.rexx benchmark
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [other]
components: [libraries, general]
applies_to:
  core: "any"
  os: [any]
  mode: [os-friendly]
tags: [icon.library, peterk, truecolor, png-icons, workbench, benchmark, openwin, arexx, performance]
related:
  - guides/testing-on-v4-hardware.md
sources:
  - "IconLib 46.4 by Peter Keunecke, Aminet util/libs/IconLib_46.4 (IconLib.guide, ThirdParty/Benchmark/OpenWin.rexx V1.8 by Daxb and tomsmart1)"
  - "Peter Keunecke, mail to WDrijver, 2026-12-04 (HoldTCbuffer1, no cache for repeated images, Build #605)"
---

## Summary

Peter Keunecke's icon.library (the TC020 TrueColor build, 51.4) decodes the
PNG/OS4 image of a TrueColor icon again on every normal-state draw. That is the
largest part of opening a Workbench drawer. `OpenWin.rexx`, shipped with the
library, is a good, repeatable benchmark for it.

This page gives no timings: there are none for Core 13062. Measure them on your
own machine.

## Details

- By design (Peter Keunecke): the decoded ARGB image is not kept, to save
  memory; an icon is usually drawn once per window. The work per draw is zlib
  inflate, the PNG unfilter and the alpha blend.
- The selected image stays decoded, so a selected-state draw is much cheaper than
  a normal one.
- **HoldTCbuffer1** (a small command in the archive's `C/`; it calls
  `IconControlA(NULL, ...)` with a private tag) keeps the first image per
  window for scrolling, resizing and dragging, freed on CloseWindow;
  TrueColor builds on RTG only. It does not speed up opening a drawer.
- There is no cache for repeated images (def_drawer and other default
  icons are decoded once per icon).

**OpenWin.rexx** (archive `ThirdParty/Benchmark/`, V1.8): opens and
closes a drawer through the Workbench ARexx port (`WINDOW <dir> OPEN`,
`CLOSE`) until at least 10 passes and 10 s, three complete runs, and prints
the average seconds per open. It measures what a user sees: directory
scan, icon loading and decoding, layout and window drawing.

- It asks for the drawer with `RequestFile` and stores the choice in
  `ENVARC:OpenWin_dir`. For a run from another computer, replace the
  `RequestFile` line with a drawer taken from the arguments.
- The drawer needs a `.info` and no spaces in its path. Choose 50+
  visible icons. Run it after a clean boot.

## Differences from AmigaOS / AROS / 68060

- The icon decoding is CPU work in icon.library; faster graphics in the
  OS do not reduce it.
- **ApolloOS R10 development builds** (RexxMast = Regina): the unchanged
  script stops at line 31, `SIGNAL ON BREAK_C`, with error 25.3
  ("Invalid sub-keyword"). ARexx's BREAK_C/D/E/F conditions are missing
  in Regina. It runs on AmigaOS ARexx; on ApolloOS it is a bug to fix in
  ApolloOS.

## Do / Don't

- DO measure Workbench drawer speed with OpenWin.rexx.
- DON'T expect HoldTCbuffer1 to speed up drawer opening; it only helps
  redraws of an open window.
- DON'T compare OpenWin.rexx results across different drawers or icon
  sets: the time is almost all icon decoding.
