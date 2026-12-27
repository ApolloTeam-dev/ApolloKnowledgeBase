---
title: Test an intermittent boot hang by letting ROMs take turns
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured]
measured_on: "Core 12900"
components: [general, libraries]
applies_to:
  core: "Core 12900"
  os: [apolloos-r10]
  mode: [os-friendly]
  board: [v4-unicorn]
tags: [rom, boot-hang, intermittent, testing, cold-boot, soft-kick, remote-testing, kickmem]
related:
  - os/best-practices/test-roms-and-boot-files-with-fallback.md
sources:
  - "Project lesson 2026-12-apolloos-r10-rad"
  - "About 250 trial cold boots on the ApolloOS-R10-Dev test V4 (DEV, V4 UniCorn, Core 12900), 2026-12-15/16"
---

## Goal

Find out whether a new ROM causes a boot hang that happens only sometimes,
and which change causes it, without hands on the machine.

## The trap: hangs come in clusters

(M, 2026-12-16) A trial ROM hung at the soft-kick in 2 to 6 of 10 cold
boots in one hour, and then booted 40 times in a row without a hang. A run
of one ROM at a time can therefore "prove" a fix that fixes nothing, or
blame a ROM that is fine.

## How to test

1. Build the candidates: the base ROM (main), the new ROM, and variants
   with one suspect change left out each.
2. Let them take turns in one run: A, B, C, A, B, C, and so on, each one a
   trial cold boot (see the related page).
3. Include a control that is known to hang. If the control does not hang
   in a run, that run proves nothing.
4. Count hangs per ROM. With 10 to 25 boots per ROM, a cause showed clearly:

| ROM | Boots | Hung |
|---|---|---|
| main | 35 | 0 |
| new ROM | 65 | 23 |
| new ROM without the early KickMem code | 25 | 0 |
| new ROM with the fix | 10 | 0 |

## See the hang

- A power cycle clears chip and fast RAM, so a debug record kept in RAM
  does not survive to explain the hang. Plan another way to see it:
  screen capture, or serial output if it works on that board.
- Look at the screen too. A crash requester (for example a network client
  that crashed) looks the same as a hang to a test that only waits for the
  network.

## A known cause: trusting old memory after a power cycle

After a power cycle RAM can still hold the old SysBase and KickMemPtr
lists, with some pointers decayed. Boot code that walks such lists early
crashed (yellow screen) or hung. Check every old list fully (inside RAM,
aligned, length limited, own magic and checksum) before using it, and hand
anything that is not yours to exec unchanged.
