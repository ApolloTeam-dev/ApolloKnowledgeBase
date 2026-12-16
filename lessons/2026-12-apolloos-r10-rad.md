---
title: "A recoverable RAD: in the ApolloOS R10 ROM: boot hangs from kept memory, afs reply bugs, and testing on a shared V4"
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code]
measured_on: "Core 12900"
components: [devs, filesys, commands, toolchain, general]
applies_to:
  core: "Core 12900"
  os: [apolloos-r10]
  mode: [os-friendly]
  board: [v4-unicorn]
tags: [ramdrive, rad, kickmem, warm-reset, afs, format, relabel, boot-hang, testing, local-transport, gas]
related: [os/best-practices/test-roms-and-boot-files-with-fallback.md]
sources:
  - "WDrijver/ApolloOS-R10-Dev PRs 85, 86, 89, 96, 97, 98 (merged 2026-12-16, tags v0.9.41 to v0.9.44)"
  - "AROS upstream 1bcf9a04ae (ROM-safe ramdrive.device 41.2), c2a7456f08 (afs ACTION_DIE reply once)"
  - "About 250 trial cold boots on DEV (V4 UniCorn, Core 12900), 2026-12-15/16"
distilled_into:
  - os/pitfalls/amigados-semicolon-starts-a-comment.md
  - toolchain/pitfalls/gas-register-name-symbols.md
  - os/pitfalls/aros-afs-action-die-replied-twice.md
  - os/best-practices/test-intermittent-boot-hangs.md
  - os/best-practices/test-roms-and-boot-files-with-fallback.md
---

## Project

ApolloOS R10 (WDrijver/ApolloOS-R10-Dev), 15 and 16 December 2026. Goal: a
RAD: disk in the ROM that survives a warm reset like AmigaOS's Recoverable
RAM Drive, set up with a Prefs program (0 to 4 disks). Along the way: afs
used-block count, Format, Relabel and Workbench disk rename fixes.

## What went well

- AROS upstream's ROM-safe ramdrive.device 41.2 dropped in unchanged.
- Keeping the disk memory on exec's KickMemPtr list (with a 'RAD!' header
  and checksum) makes RAD: survive a warm reset, up to 640 MB tested.
- Letting ROMs take turns in one boot run (main, candidate, known-bad
  control) found the cause of an intermittent hang that one-ROM runs hid.

## What went wrong

- **Early KickMem reservation hung the boot.** The first version reserved
  every old KickMemPtr list early in `rom/boot/start.c`. After a power
  cycle, RAM can still hold an old SysBase and lists with decayed
  pointers. Walking them gave a yellow screen (exception) and, later,
  intermittent hangs at the soft-kick (2 to 6 in 10 boots). Fix: touch old
  lists early only when there are no kick tags and every list is a valid
  RAD block ('RAD!' + checksum); everything else goes to exec as before.
- **`;` in a transport shell command.** `makedir X; rename A B` sent as
  one line ran only the makedir: in the AmigaDOS Shell `;` starts a
  comment. A RAD mountlist that should have moved stayed on the card,
  and the flash ROM's old ramdrive (2 MB limit) stopped the boot at a
  "Read error 30" requester that only a hand click could clear.
- **afs replied to ACTION_DIE twice** (older AROS trees). The second reply
  landed on the handler's own port; the next DoPkt raised AN_AsyncPkt
  ("unexpected DOS packet received"), and Continue hung the machine.
- **afs answered packets during a full Format.** Another program read the
  half-overwritten disk: "Wrong checksum on block 5120". Classic FFS
  answers "no disk" while the volume is inhibited; afs 41.11 now does too.
- **A device and its volume with the same name.** Device RAD: with volume
  "RAD": dos `Format()` found the volume first and failed ("not mounted").
- **A second bootable card took over the boot.** A scratch SD card with an
  ApolloOS install booted instead of the CF card; its DHCP client crashed
  (0x8100000F) and DEV dropped off the network. Sign: two Workbench
  volumes with the same name.

## What the AI got wrong

- Assumed memory after a power cycle is clean, so old KickMem lists could
  be trusted if they "looked" valid.
- Judged the hang from single-ROM runs: 40 clean boots in a row of the
  faulty ROM looked like a fix. The hangs come in clusters.
- Sent several Shell commands joined with `;` and checked only the
  return code, not the result.
- Named a C global `status` and first read the assembler error as a
  compiler bug. The cause is `-fno-leading-underscore` (used by the
  ApolloOS/AROS build): C symbols lose their `_`, and GNU as reads names
  like `status`, `sr` or `d0` as registers.
- Left a card file (RAD mountlist) that only works with the trial ROM;
  the flash ROM then could not boot without a hand action.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Early KickMem walk hangs boots | (M) | Core 12900 | Trial cold boots, ROMs in turn: main 0/35, PR 89 before fix 23/65, PR 89 without the early code 0/25, PR 85 and 89 with fix 0/10 each |
| RAD: survives warm resets | (M) | Core 12900 | 4 disks (10, 20, 32, 64 MB; also 256 and 640 MB) with files, sha256/TreeCmp identical after 4 warm resets and Ctrl-Amiga-Amiga; empty after a power cycle |
| `;` starts a comment in a Shell line | (M) | any | `makedir X; rename A B` over the local transport: only makedir ran |
| afs replies ACTION_DIE twice | (SRC) rom/afs/main.c; AROS c2a7456f08 | any | AN_AsyncPkt alert on RemRAD, gone after the fix |
| Format reads a disk being overwritten | (M) | Core 12900 | Full Format of a 5 MB RAD disk from the window: checksum requester; none with afs 41.11 |
| With `-fno-leading-underscore`, a C symbol named like a 68k register fails in GNU as | (M) | any | ApolloCrossDev GCC 6.5, `-O2 -m68080 -fno-leading-underscore`, `static int <name>; g(&<name>);`: fails for status, sr, pc, usp, ccr, d0, a0, sp, fp, vbr, ssp, zpc, fpcr, fpsr, cacr, acr0, macsr, mask, isp, msp, pcr, fp0, mmusr, tc; builds for bpc, e0, e23, b0, b7, and for every name without the flag |

## Candidates for distillation

- `os/pitfalls/amigados-semicolon-starts-a-comment.md`: one command per
  line (or a script run with Execute) over the local transport; check
  each step's result.
- `toolchain/pitfalls/gas-register-name-symbols.md`: with
  `-fno-leading-underscore`, never name a C symbol like a 68k register.
- `os/pitfalls/aros-afs-action-die-replied-twice.md`: dismount = RemDosEntry,
  ACTION_DIE, put the entry back if refused; afs must reply once.
- `os/best-practices/test-intermittent-boot-hangs.md`: interleave ROMs,
  include a known-bad control, count hangs per ROM; a power cycle wipes
  RAM so plan another way to see a hang (capture); look at the screen,
  a crash requester looks like a hang to a network-only check.
- Add to `os/best-practices/test-roms-and-boot-files-with-fallback.md`:
  never leave card files that only the trial ROM can handle; guard them
  in the Startup-Sequence by the ROM module's version.
- Add to the same page or a pitfall: a second bootable card (SD) can take
  over the boot; two volumes with the same name are the sign.
