---
title: ApolloFlash, ApolloMap and ApolloControl (Apollo V4 CLI tools)
type: reference
owner: WDrijver
status: verified
origin: human
basis: [measured, other]
measured_on: "Core 12895"
components: [commands, hardware]
applies_to:
  core: "any"
  os: [any]
  board: [v4-standalone, v4-unicorn, v4-icedrake, v4-manticore, v4-firebird]
last_verified: 2026-12-12
tags: [apolloflash, apollomap, apollocontrol, flash, core, jic, rom, softkick, settings]
related:
  - os/apolloos-specific-on-v4.md
  - os/apolloos-and-amigaos-on-v4.md
sources:
  - "WDrijver (ApolloTeam), the purpose of the three tools, 2026-12-11"
  - "ApolloSoftware README, section Cores and ROM (github.com/ApolloTeam-dev/ApolloSoftware), 2026-12-11"
  - "ApolloFlash 2.31, ApolloMap 2.31 and ApolloControl 2.23: their templates and ApolloControl's HELP, read on an Apollo V4 Unicorn, Core 12895, 2026-12-11"
  - "ApolloFlash 2.31 flashing Core 12899 (UNICORN_12899_x14_18.jic) on an Apollo V4 Unicorn running Core 12895, 2026-12-11 (ApolloOS-R10-Dev ROADMAP, section Core 12899 on DEV)"
  - "ApolloFlash 2.31 flashing Core 12900 (UNICORN_12900_x14_16.jic) on an Apollo V4 Unicorn running Core 12899, YES answered from a file by input redirection, 2026-12-12"
  - "ApolloOS R10 S/Startup-Sequence and ReadMe (ApolloOS-R10-Dev release/), 2026-12-11"
---

## Summary

Three Apollo Team CLI tools in `C:` do the V4-specific work that no AmigaOS
or AROS command does: **ApolloFlash** flashes a Core (which includes the
ROM) or a ROM only, **ApolloMap** soft-kicks a ROM, and **ApolloControl**
reads and sets Apollo V4 settings. They are the official way to do these
things on a V4, under ApolloOS and AmigaOS alike.

## Details

All three print their version, then the board and the running core, e.g.
`Apollo Card: Apollo V4 Unicorn (Core: 12895)`. ApolloUpdate (ApolloOS R10)
uses ApolloFlash to install a Core or ROM it downloaded.

### ApolloFlash: flash a Core or a ROM

Template (version 2.31): `ROMIMAGE/A,EXTROM/K,FORCE/S`.

- `ApolloFlash <core>.jic` flashes a **Core**: the FPGA logic of the board,
  one `.jic` file per board model (e.g. `UNICORN_12899_x14_18.jic`,
  8,388,831 bytes). A core flash also overwrites the ROM and the Expansion
  ROM in flash.
- `ApolloFlash <rom>` flashes a **ROM only**: the 1 MB Kickstart (main ROM
  at `$F80000`, extended ROM at `$E00000`; flash `$750000`-`$7FFFFF`), for
  example ApolloOS R10's `SYS:ApolloUpdate/ROM/ROM`. A ROM in flash boots
  without a soft-kick.

Flashing a core, as measured with version 2.31 (Core 12895 to Core 12899):

1. It checks the file: `.JIC CORE for: Apollo V4 Unicorn`, and compares
   `ApolloFlash Internal Layout Code` with `.JIC CORE file Layout Code`.
2. It shows a disclaimer (triple-check that the file is meant for your
   board; you need a USB-Blaster to recover if flashing fails) and asks to
   type `YES` and press Return.
3. It writes the core (`JIC offset 157, JIC size 8388608`) with a byte
   countdown, about 2 minutes, and ends with
   `CORE flashing done. You need to Power-off - Wait 10 seconds - Power on`.
4. The new core runs after that power cycle, not after a reset:
   `ApolloControl CORE` then shows the new number.

ApolloFlash reads the `YES` from standard input, so a flash can run
without anyone at the keyboard (from a script or a remote shell): put a
file holding `YES` and a newline next to the image and redirect it, e.g.
`C:ApolloFlash RAM:UNICORN_12900_x14_16.jic <RAM:yes.txt`. Measured with
2.31 for a core (Core 12899 to 12900) and for a ROM only; the output is the
same as typed by hand. The redirected `YES` also answers the disclaimer
without a look at the board line, so check the file is meant for the board
before you start (name, size), read `.JIC CORE for:` and the layout codes
in the output afterwards, check that it ends with `flashing done`, then
power-cycle.
Copy the image to `RAM:` first and compare its checksum with the source.

`EXTROM/K` and `FORCE/S` are not covered here.

### ApolloMap: soft-kick a ROM

Template (version 2.31): `ROMIMAGE/A,EXTROM/K,FORCE/S`.

`ApolloMap <rom>` maps a ROM image over the ROM in flash and restarts into
it (a soft-kick), so a ROM can be tried without flashing it. ApolloOS R10's
ReadMe: "To try the ROM without flashing, start it with
`ApolloMap SYS:ApolloUpdate/ROM/ROM`". ApolloOS R10's development cards
run ApolloMap from S:Startup-Sequence, right after `ApolloControl ID=2`;
when the mapped ROM already runs, ApolloMap does nothing, so the boot
continues.

### ApolloControl: read and set Apollo V4 settings

Version 2.23, `ApolloControl HELP`:

| Argument | Board | Does |
|---|---|---|
| `BFN=BOARDFULLNAME/S` | V2 and V4 | output the board's full name |
| `BI=BOARDID/S` | V2 and V4 | output the board identifier |
| `BF=BOARDFAMILY/S` | V2 and V4 | output the board family |
| `BN=BOARDNAME/S` | V2 and V4 | output the board name |
| `BO=BOARD/S` | V2 and V4 | output board information |
| `CO=CORE/S` | V2 and V4 | output the core revision |
| `CP=CPU/S` | V2 and V4 | output CPU information |
| `DE=DETECT/S` | V2 and V4 | return code 0 when an AC68080 is detected |
| `FP=FPU/N` | V2 and V4 | FPU mode: 0 = off, 1 = on |
| `HZ=CPUHERTZ/S` | V2 and V4 | output the CPU frequency (MHz) |
| `ID=IDESPEED/N` | V2 and V4 | IDE speed: 0 = slow, 1 = fast, 2 = faster, 3 = fastest |
| `SD=SDCLOCKDIV/N` | V2 and V4 | SD port clock divider: 0 = fastest, 255 = slowest |
| `SE=SETENV/S` | V2 and V4 | create environment variables |
| `SN=BOARDSERIAL/S` | V2 and V4 | output the board serial number |
| `TU=TURTLE/N` | V2 and V4 | turtle mode: 0 = off, 1 = A500, 2 = A1200, 3 = A4000 |
| `VB=VBRMOVE/N` | V2 and V4 | VBR location: 0 = Chip RAM, 1 = Fast RAM |
| `GM=GRAPHICMODE/N` | V4 only | graphics mode: 0 = AGA, 1 = OCS |
| `SC=SCANLINES/N` | V4 only | scanlines: 0 = off, 1 = default, 2 = alternative |
| `ZO=ZOOM/N` | V4 only | zoom: 0 = off, 1 = 320x200, 2 = 320x240, 3 = 320x256 |
| `ZH=ZOOMHORIZONTAL/N` | V4 only | zoom horizontal shift, 0 to 62 |
| `ZV=ZOOMVERTICAL/N` | V4 only | zoom vertical shift, 0 to 126 |
| `SA=SAGAMODE/N` | V4 accelerators, Core 11350+ | flash the accelerator's SAGA mode: 0 = CRT, 1 = SAGA |

ApolloOS R10's S:Startup-Sequence runs `C:ApolloControl >NIL: ID=2`
(IDE speed "faster") early in the boot.

## Differences from AmigaOS / AROS / 68060

- An AmigaOS or AROS developer expects a ROM to be changed with a
  third-party soft-kicker or by burning chips, and a CPU board's settings
  to be in jumpers or a vendor tool of its own. On a V4 these three tools
  do it, and a core update is a file flashed from the running system.
- A core is not only CPU and chipset logic: flashing it replaces the ROM in
  flash too. Flash your own ROM again afterwards if you used one.
- A reset does not load a new core; a power cycle (off, wait 10 s, on) does.

## Do / Don't

- DO check the core number with `ApolloControl CORE` before and after a
  core flash, and keep the `.jic` that ran before.
- DO try a new ROM with ApolloMap first; flash it with ApolloFlash once it
  boots.
- DO use `ApolloControl DETECT` (return code 0) in scripts that must only
  run on a 68080.
- DON'T flash a `.jic` meant for another board model: ApolloFlash names the
  board the file is for; read it before typing `YES`.
- DON'T power off while ApolloFlash writes; a failed core flash needs a
  USB-Blaster to recover.
