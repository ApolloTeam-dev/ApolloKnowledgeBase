---
title: "ApolloLib: old versions, cleanup at exit, and the limits that remain"
type: pitfall
owner: WDrijver
status: reviewed
origin: ai-assisted
basis: [source-code]
components: [toolchain, saga-audio-arne, saga-video-isabelle]
applies_to:
  core: "any"
  os: [any]
tags: [apollolib, bugs, timer, takeover, ammx, pointer, sound]
related:
  - toolchain/apollolib/index.md
  - toolchain/apollolib/picture.md
  - toolchain/apollolib/sound.md
  - toolchain/apollolib/system-and-timing.md
sources:
  - "ApolloLib, github.com/WDrijver/ApolloCrossDev Projects/ApolloLib, commit 07a73ef (2026-12-27)"
---

## Symptom

- A program built with an old ApolloLib fills, swaps or blits garbage, crashes, or
  shows no pointer.
- A program crashes some time after it exits, or never gets the Workbench back.
- A sound plays wrong or not at all.

## Cause

**An old ApolloLib.** Versions before commit 07a73ef (2026-12-27) don't work on
Core 12991: they use 64-bit AMMX and an old address for the pointer image.

**A missing counterpart at exit.** `ApolloTimer`, `ApolloTakeOver`, `ApolloForbid`
and `ApolloDisable` must be undone by the program.

**Limits of the library** (SRC):

| Function | Limit |
|---|---|
| `ApolloPlaySound` | 8-bit stereo can't play (Arne's stereo mode is 16-bit); 8-bit WAV samples are unsigned and are not converted to the signed format Arne expects |
| `ApolloPlaySound` | A sound without format information (`bitspersample` 0, for example RAW) plays as 16-bit stereo |
| `ApolloPlaySound` | The free-channel search starts at channel 1 |
| `ApolloPlay`, `ApolloPlayFile` | Subtract 32 sample pairs from the length, without an explanation |
| `ApolloLoadPicture` | Keeps its file state in `static` variables: not reentrant |
| `ApolloRelease` | Restores the priority saved by `ApolloTakeOver`; called without it, it sets priority 0 |

## Wrong

```c
ApolloTakeOver();
ApolloTimer();
/* ... */
return 0;                 /* Workbench stays closed; next VBlank jumps into freed code */
```

## Right

```c
ApolloTakeOver();
ApolloTimer();
/* ... */
ApolloTimerStop();
ApolloRelease();
return 0;
```

## Detection

- Look for `ApolloCopyLongsToPort` in the project's `ApolloCrossDev_Lib.h`. If it is
  missing, that copy is too old.
- Read GFXMODE back at `$DFE1F4` after `ApolloShowPicture`: the high byte
  must match the picture's size (see
  [chunky-plane.md](../../core/saga-registers/chunky-plane.md)).

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Old versions use 64-bit AMMX and `$DFD000` | (SRC) | any | ApolloCrossDev #48 and #49 |
| The limits | (SRC) | any | Code reading of commit 07a73ef |
