---
title: V4 flash and ROM layout (ApolloFlash, ApolloRAM, the .jic file)
type: reference
owner: WDrijver
status: draft
origin: ai-assisted
basis: [other, source-code]
components: [hardware]
applies_to:
  core: "any"
  os: [any]
  board: [any]
tags: [hardware, flash, rom, kickstart, jic, core, exp, drivers, hrtmon, bootmenu, fpsp, layout, memory-map]
related:
  - hardware/index.md
  - hardware/v4-generic/memory.md
  - os/commands/apollo-v4-cli-tools.md
sources:
  - "WDrijver (maintainer), layout sheet ApolloCore-Layout (ApolloFlash 8 MB and ApolloRAM 2 MB), 2026-12-26"
  - "UNICORN_12900_x14_16.jic, UNICORN_12952_x14_15.jic and UNICORN_12969_x14_18.jic, read on a Mac, 2026-12-26: file structure, CRC, NOVA blocks; both ROM slots unpack to R9.9-RC04-beta"
  - "ApolloMapFlash source, pknova7.c (NOVA packer), 2026-12-26"
  - "ApolloUpdate source, romprep.h: the EXP is 256 KB, flash $710000-$74FFFF, unpacked to $F00000-$F3FFFF, 2027-01-01"
  - "EXP 48.18-beta read back from a V4, $F00000-$F3EFFF the same as the file, 2026-12-18"
---

## Summary

A V4 has 8 MB of flash. The first 6 MB hold the FPGA core. The last 2 MB
hold the FPU support code, HRTmon, the boot menu and boot picture, the user
settings, the Apollo drivers (EXP) and two packed copies of the 1 MB
Kickstart ROM. At start-up these parts are unpacked into the 2 MB ApolloRAM
area at `$E00000`-`$FFFFFF`. A core `.jic` file contains the whole 8 MB
flash image, so a core flash replaces the ROM, the EXP and the user settings
as well.

## Details

### ApolloFlash (8 MB)

The flash is 8 MB of 64 KB blocks. MB #0 to #5 (`$000000`-`$5FFFFF`) are the
FPGA core ("ApolloCore"). MB #6 and #7:

| Flash | Blocks | MB #6 | Flash | Blocks | MB #7 |
|---|---|---|---|---|---|
| `$600000` | 0 | Apollo FPU (exception table + FPSP) | `$700000` | 0 | Apollo User Settings |
| `$610000` | 1 | (free) | `$710000` | 1-4 | Apollo Drivers (EXP), 256 KB |
| `$620000` | 2 | Apollo HrtMon | | | |
| `$630000` | 3 | Apollo BootMenu | | | |
| `$640000` | 4 | Apollo BootPicture | | | |
| `$650000` | 5-15 | Kickstart ROM, **Backup** copy (packed) | `$750000` | 5-15 | Kickstart ROM, **Flashable** copy (packed) |

- **Two ROM copies.** `ApolloFlash <rom>` writes only the Flashable copy at
  `$750000`. The boot menu's second entry (F2) unpacks the Backup copy at
  `$650000`. A core `.jic` writes both.
- **ROM slot size.** A slot is 11 blocks = 720,896 bytes. Its last 8 bytes
  are the `APOLLO` marker (`$6FFFF8`, `$7FFFF8`): the text `APOLLO`, the
  layout code and the board ID (`CORE_JIC_ID`; 8 = UniCorn, 5 = Standalone).
  So the packed ROM may be at most 720,888 bytes; the rest is `$FF`.
- **Packing.** The FPU, HrtMon, BootMenu, Drivers and ROM blocks are NOVA
  packed (`NOVA`, long unpacked size, long packed size including this
  12-byte header, then the tokens; packer `pknova7.c` in ApolloMapFlash). A
  NOVA block has no checksum. The boot picture is stored unpacked.
- **The FPU block belongs to the core.** It differs between cores,
  so never copy it from another `.jic`.
- **User settings** are empty (`$FF`) in a `.jic`: a core flash clears them.

### ApolloRAM (2 MB, `$E00000`-`$FFFFFF`)

| Address | Size | V4 Standalone (V4SA) | Other V4 models |
|---|---|---|---|
| `$E00000` | 512 KB | ApolloROM.2: Kick 3.1 ExtROM (first half of the 1 MB ROM) | same |
| `$E80000` | 256 KB | (free) | Zorro II |
| `$EC0000` | 256 KB | Apollo HrtMon | Zorro II |
| `$F00000` | 256 KB | Apollo Drivers (EXP) | same |
| `$F40000` | 64 KB | Apollo FPU | same |
| `$F50000` | 64 KB | Apollo BootMenu | same |
| `$F60000` | 64 KB | Apollo BootPicture | same |
| `$F70000` | 64 KB | Free / early stack | same |
| `$F80000` | 512 KB | ApolloROM.1: Kick 3.1 (second half of the 1 MB ROM) | same |

When Kick 1.3 runs, `$F80000`-`$FBFFFF` holds the Kick 1.3 ExtROM and
`$FC0000`-`$FFFFFF` Kick 1.3 itself.

The 1 MB ROM image is the `$E00000` half followed by the `$F80000` half.
Each half has a Kickstart checksum of `$FFFFFFFF`.

### The .jic file

A core file (e.g. `UNICORN_12969_x14_18.jic`, 8,388,831 bytes) is a Quartus
JIC for an EPCS64. All numbers are little-endian:

| File offset | Content |
|---|---|
| `$00` | `JIC\0`, long 0, long 8 (number of blocks), then blocks of word tag, long length, data |
| `$12`-`$84` | tags `$01` `$02` `$03` `$1B`: Quartus version, `5CEFA5`, `Untitled`, `EPCS64` |
| `$91` | tag `$1C`: 12-byte header, then the 8 MB flash image from **`$9D`** (flash address = file offset - `$9D`) |
| `$8000A3`, `$8000B1` | tags `$1E` `$1A`: the same in every file seen |
| `$8000DD` | tag `$08`: **CRC-16/X-25** (polynomial `$8408` reflected, start `$FFFF`, result inverted) over the whole file before these 2 bytes, low byte first |

- The flash image is stored with the **bits of every byte reversed**. The
  two `APOLLO` markers are not reversed.
- The CRC is the only checksum over the image. After a change to the image,
  write a new CRC, or ApolloFlash and the USB-Blaster refuse the file.

## Differences from AmigaOS / AROS / 68060

- A classic Amiga has its Kickstart in a mask ROM or EPROM at `$F80000`. On a
  V4 the ROM sits packed in flash and is unpacked into RAM at start-up, and a
  core update replaces it too.
- The 1 MB ROM uses both `$E00000` (normally the extended ROM area) and
  `$F80000`.

## Do / Don't

- DO check that the ROM inside a new core's `.jic` uses only instructions the
  core supports before flashing it. The core has no 64-bit AMMX
  (LOAD, STORE and others): a ROM that still uses it does not boot. Swap in a matching ROM: write both ROM slots and
  a new CRC.
- DO keep the previous `.jic` to go back to, and a USB-Blaster at hand when a
  flash may fail to boot.
- DON'T copy the FPU block between cores: it belongs to its core.
- DON'T expect saved user settings to survive a core flash.

## Open questions

- Is the last 4 KB of the EXP area (`$F3F000`-`$F3FFFF`) usable? On an
  older core it did not read back as in the EXP file; the rest did. Not
  measured on a current core.
- That a normal power-on starts the Flashable copy (`$750000`) follows from
  the names and from ApolloFlash writing only that copy; the sheet does not
  say it in words.
