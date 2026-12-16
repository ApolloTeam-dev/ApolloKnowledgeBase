---
title: "ApolloOS R10 RAD: and Format: shell comments, register-named symbols, afs packet bugs, boot-hang testing"
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code]
measured_on: "Core 12900"
components: [filesys, commands, toolchain, general]
applies_to:
  core: "any"
  os: [apolloos-r10]
  mode: [os-friendly]
  board: [v4-unicorn]
tags: [ramdrive, afs, ffs, action-die, inhibit, format, amigados-shell, comments, gas, register-names, leading-underscore, boot-hang, soft-kick, testing]
related:
  - os/best-practices/test-roms-and-boot-files-with-fallback.md
  - toolchain/c-compiler-options.md
sources:
  - "WDrijver/ApolloOS-R10-Dev PR 85, 89, 96, 97, 98 (2026-12-15/16)"
  - "AROS upstream commit c2a7456f08 (afs: reply to ACTION_DIE once)"
  - "DEV (V4 UniCorn, Core 12900): about 250 trial cold boots, 2026-12-15/16"
---

## Project
ApolloOS R10 (WDrijver/ApolloOS-R10-Dev), 2026-12-15 and 2026-12-16: RAD:
as a ROM RAM drive (ramdrive.device), Prefs/RAD with C:RADMount and
C:RemRAD, the afs (FFS) handler fixes, Relabel by device and volume name,
and Format with QUICK as the default. Tested on DEV over the local
transport, with screen capture and the power plug.

## What went well
- Every change ran first as a trial ROM, soft-kicked by the dev
  Startup-Sequence with an automatic fallback; no V4 had to be reflashed to
  recover.
- Screen capture showed what the local transport could not: requesters,
  boot hangs, and a Format window that never redrew while an SD handler
  kept the CPU busy.

## What went wrong
- A one-line shell command with `;` between two commands, sent over the
  local transport, ran only the first command. An old mountlist stayed in
  place and the next boot stopped at a read-error requester.
- Removing a RAD disk (ACTION_DIE to its afs handler) raised "unexpected
  DOS packet received" (AN_AsyncPkt); Continue hung the machine.
- The first boot of a trial ROM hung at the soft-kick in clusters: 40 boots
  in a row were fine, then 6 of 10 hung.
- A second bootable card in the V4 (a scratch SD card) took over the boot;
  its DHCP client crashed and the V4 dropped off the network.
- A full format of a small RAD disk showed "Wrong checksum on block 5120"
  from afs while the disk was inhibited and half overwritten.

## What the AI got wrong
- It treated `;` as a command separator, as in a Unix shell. In the
  AmigaDOS Shell `;` starts a comment: the rest of the line is ignored with
  no error and a return code of 0.
- It named a C global `status` and read the assembler error as a compiler
  bug. The cause is the build flag `-fno-leading-underscore`, which ApolloOS
  (AROS) uses: C symbols are then emitted without `_`, and GNU as reads
  names like `status`, `sr`, `pc`, `sp`, `fp`, `d0`, `a0`, `usp`, `vbr`,
  `cacr`, `fpcr`, `fp0`, `tc` and `mask` as register names.
- It compared boot-hang rates one ROM at a time and drew conclusions from
  runs that fell in a good or a bad cluster.
- It took the network check alone as "booted" or "hung"; a crash requester
  on screen looked the same as a hang.
- It assumed afs refuses packets while inhibited, as FFS does; the AROS afs
  answered Lock and Examine from the inhibited disk.

## Evidence
| Claim | Source | Core | Method |
|---|---|---|---|
| `;` starts a comment in the AmigaDOS Shell; the rest of the line is skipped | (M) | Core 12900 | `makedir X; rename A B` over the local transport: X created, rename not run, rc 0 |
| With `-fno-leading-underscore`, a C symbol named like a 68k register fails in GNU as ("symbol `status' is already defined", "register value used as expression") | (M) | any | ApolloCrossDev GCC 6.5, `-O2 -m68080 -fno-leading-underscore`, `static int <name>; g(&<name>);`: fails for status, sr, pc, usp, ccr, d0, a0, sp, fp, vbr, ssp, zpc, fpcr, fpsr, cacr, acr0, macsr, mask, isp, msp, pcr, fp0, mmusr, tc; builds for bpc, e0, e23, b0, b7 and for every name without the flag |
| Older AROS afs replies to ACTION_DIE twice; the second reply lands on the handler's own port and the next DoPkt raises AN_AsyncPkt | (SRC) rom/afs main.c; AROS c2a7456f08 | Core 12900 | RemRAD on DEV: alert before the fix, none after |
| Trial-ROM boot hangs came in clusters | (M) | Core 12900 | about 250 cold boots on DEV with candidate ROMs taking turns: 40 good in a row, then 6 of 10 hung |
| A power-cycle clears chip and fast RAM, so a record in RAM does not survive a hang | (M) | Core 12900 | after each hang on DEV the power-cycle left no trace of the failed boot in RAM; only screen capture showed it |
| A second bootable card can take over the boot | (M) | Core 12900 | DEV with a scratch SD card holding a system: booted from SD, two Workbench volumes with the same name, its DHCP client crashed |
| afs answered packets while inhibited; a full format then read a half-overwritten root block | (M), (SRC) rom/afs main.c mediacheck() | Core 12900 | GUI full format of a 5 MB RAD disk: "Wrong checksum on block 5120"; none after ERROR_NO_DISK while inhibited (afs 41.11) |

## Candidates for distillation
- `os/pitfalls/amigados-semicolon-starts-a-comment.md`: send one command
  per call, or put several in a script and run it with Execute; check each
  result (list, sum), not only the return code.
- `toolchain/pitfalls/gas-register-name-symbols.md`: with
  `-fno-leading-underscore` (ApolloOS/AROS builds) never name a C symbol
  like a 68k register; the list above. Also a line in
  `toolchain/c-compiler-options.md`.
- `os/pitfalls/aros-afs-action-die-replied-twice.md`: reply once, clear
  dn_Task, answer queued packets (AROS c2a7456f08). When dismounting a disk
  yourself: RemDosEntry first, then ACTION_DIE, and put the entry back if
  the handler refuses. Add: afs must answer ERROR_NO_DISK while inhibited.
- `os/best-practices/test-intermittent-boot-hangs.md`: let candidates take
  turns in one run (A, B, C, A, B, C, ...) with a control known to hang,
  count hangs per ROM, watch the screen with capture, and plan for RAM
  being wiped by the power-cycle. Link from
  `os/best-practices/test-roms-and-boot-files-with-fallback.md`.
- `os/pitfalls/second-bootable-card-takes-over-boot.md`: a second card with
  a bootable system can win the boot; two Workbench volumes with the same
  name are the sign.
