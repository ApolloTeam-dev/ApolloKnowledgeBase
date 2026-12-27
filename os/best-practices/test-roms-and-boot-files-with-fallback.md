---
title: Test a new ROM or boot file on a V4 with a cold boot and an automatic fallback
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured]
measured_on: "Core 12895"
components: [libraries, commands, general]
applies_to:
  core: "Core 12895+"
  os: [apolloos-r10]
  mode: [os-friendly]
tags: [rom, soft-kick, apollomap, cold-boot, warm-reboot, remote-testing, trial, fallback, startup-sequence, libs]
related:
  - os/best-practices/test-intermittent-boot-hangs.md
  - os/apolloos-specific-on-v4.md
  - os/apolloos-and-amigaos-on-v4.md
sources:
  - "Project lesson 2026-12-apolloos-r10-rad"
  - "ApolloOS-R10-Dev (private), docs/dev-workflow.md and the dev Startup-Sequence, 2026-12-09 to 2026-12-11"
  - "Measured on the ApolloOS-R10-Dev test V4, Core 12895 and 12899, 2026-12-09 to 2026-12-11: trial ROMs, library trials, power cycles over a switched plug"
---

## Goal

Robustness of remote testing. An agent or developer that tests a new ROM or a
file the boot loads (a library, a device, workbench.library) on a V4 it
reaches only over the network must never leave the machine unbootable, and
must know that the boot it checks really used the new file.

## The trap: a warm reboot proves nothing for a soft-kicked ROM

A ROM loaded with ApolloMap (soft-kick) stays mapped over a warm reboot.
After a warm reboot the machine still runs the ROM that was mapped before,
whatever file now sits on disk, and a check that "the new ROM boots" passes
without the new ROM ever being started. Only a **cold** boot (power off and
on) starts from the flash ROM and runs the mapping step again.

Rule: every ROM or boot-file test ends with a cold boot. On a remote V4, put
its power on a switched plug the agent can drive, and check afterwards that
the machine really went down (uptime, or a marker file the boot renames).

## Trial ROM with an automatic fallback

Keep the ROM to test apart from the ROM in normal use, and let the
Startup-Sequence move a marker before it maps anything:

1. Copy the new ROM to `ROM.try`, check its checksum on the V4, wait a few
   seconds (let the filesystem write it), cold boot.
2. The Startup-Sequence renames `ROM.try` to `ROM.trying`, syncs the
   volume, then maps it. A small command that compares the running ROM with
   a file (return code 0 when equal) confirms the new ROM runs.
3. A hang: power-cycle. The flash ROM boots, the Startup-Sequence finds
   `ROM.trying`, renames it to `ROM.failed` and maps the normal `ROM`.
4. Promote only after a check: copy it to `ROM`, and after a passed **cold**
   boot also to `ROM.fallback`. Keep the replaced ROMs in a dated backup
   drawer.
5. The normal ROM gets the same guard: write `ROM.booting` before the kick,
   delete it once the network daemon runs. Found at the next cold boot, it
   means the normal ROM hung: it becomes `ROM.bad` and `ROM.fallback` is
   mapped.

## Library trial (files the boot loads)

The same idea for disk files:

1. Arm: move the old file to a trial drawer (`old/<path>`), put the new one
   in place, write an `armed` marker, sync the volume.
2. Cold boot: the Startup-Sequence turns `armed` into `booting`.
3. Check, then confirm by deleting the trial drawer. Confirm before any
   other reboot: an unconfirmed trial is undone at the next boot.
4. A hang: power-cycle. The Startup-Sequence finds `booting`, puts the old
   files back and marks the trial `failed`.

Pitfall: a file loaded **before** the Startup-Sequence's trial block runs
(on ApolloOS R10: workbench.library) cannot be undone by that block in the
same boot. A broken one needs two power cycles before the old file is back.

## A bad card write looks like a build fault

A dev card written badly gave boot problems that looked like a compiler or
build fault; the same image written again booted fine. Write card images
with a tool that verifies the write (for example balenaEtcher), and before
blaming a build, compare the files on the card with the image.

## Card files that only the trial can handle

A trial often comes with new files on the card (a mountlist, a script). If
the trial ROM fails, the next cold boot runs the flash ROM with those files,
and an old module can stop that boot. (M, 2026-12-15) A RAD: mountlist for
a 10 MB disk stopped the flash ROM (whose ramdrive.device made at most 2 MB)
at a "Read error" requester that only a hand click could clear. Guard such
files in the Startup-Sequence by the version of the module they need (for
example `Version ramdrive.device 41 2`), so an older ROM skips them.

## A second bootable card takes over the boot

A card in a second slot (an SD card, say) that holds a bootable system can
win the boot over the dev card. The machine then runs that other system,
which may crash or have no network, and the test looks like a ROM fault.
(M, 2026-12-16) The sign is two Workbench volumes with the same name.
Before a remote test series, check which volume the machine booted from.

## Evidence

Used for every ROM and boot-file step of ApolloOS-R10-Dev from 2026-12-09 to
2026-12-11 (tags v0.9.0 to v0.9.25), over the network with the local
transport. Hung trial ROMs and libraries came back by a power cycle alone,
without hands on the machine.
