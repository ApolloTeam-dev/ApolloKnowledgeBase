---
title: vasm assembler options
type: reference
owner: WDrijver
status: reviewed
origin: ai-assisted
components: [toolchain, cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [vasm, assembly, ammx, devpac]
related:
  - toolchain/index.md
  - toolchain/project-makefile.md
  - toolchain/pitfalls/vasm-bare-load-directive.md
sources:
  - "github.com/WDrijver/ApolloCrossDev Projects/_makefiles/Makefile"
  - "github.com/WDrijver/ApolloCrossDev GCC-6.50-Dev-Linux.sh"
  - "vasm documentation (Volker Barthelmann, Frank Wille)"
  - "lessons/2026-11-akb-verification.md"
  - "Flype44, notes on writing AMMX code (the `machine ac68080` directive, untried GCC inline AMMX), hypotheses checked by WDrijver 2026-12-06"
  - "WDrijver, checks with vasm 2.0g and m68k-amigaos-as of ApolloCrossDev GCC-6.50-Dev (install of 2026-11-25), 2026-12-06"
---

## Summary

Assemble 68080 code with `vasmm68k_mot`: vasm built for m68k with Motorola
syntax. Standard options: `-Fhunk -m68080 -m68881 -opt-speed`, with the DevPac
includes on the include path. **ApolloCrossDev ships vasm 2.0f, which with
`-m68080` silently creates PC-relative destinations that the 68080 can
miscompute:** read [vasm-pc-relative-destination.md](pitfalls/vasm-pc-relative-destination.md).

## Details

### Binary

ApolloCrossDev builds vasm 2.0f from `Compilers/_archives/vasm` with
`make CPU=m68k SYNTAX=mot` and installs `vasmm68k_mot` and `vobjdump` in
`<prefix>/bin`.

### Standard options

| Option | Meaning |
|---|---|
| `-Fhunk` | Output AmigaOS hunk object files, linkable with `m68k-amigaos-gcc` |
| `-m68080` | Accept the 68080 instruction set (a `machine ac68080` line in the source does the same) |
| `-m68881` | Accept FPU instructions |
| `-opt-speed` | Prefer optimizations for speed, even if code gets larger |
| `-I<prefix>/m68k-amigaos/DevPac/Include` | DevPac include files |

Debug options in the Makefile template: `-linedebug` (source line debug
information) and `-kick1hunks` (only hunk types that Kickstart 1.x
understands).

Other useful options:

| Option | Meaning |
|---|---|
| `-no-opt` | Turn off all optimizations, including the PC-relative destination rewrite. Use it for byte-exact round trips and CPU tests; optimize by hand |
| `-L <file>` | Write a listing: use it to check encodings |
| `-devpac` | Devpac compatibility mode |

`-m68080` and a `machine ac68080` line in the source are equivalent: with
either, vasm accepts the 68080 and AMMX instructions and writes the same bytes;
with neither it rejects them. Put the line first in the source, before any
code (see [vasm-bare-load-directive.md](pitfalls/vasm-bare-load-directive.md)).
CI assembles this block without `-m68080`:

```asm
; kb:compile
; kb:opts -m68881 -opt-speed
; kb:expect fe18 0801 fe09 8a14 fe19 a004
	machine	ac68080
	section	code,code
	load	(a0)+,e0
	paddusb	e1,e0,e2
	store	e2,(a1)+
	rts
```

```sh
vasmm68k_mot -Fhunk -m68080 -m68881 -opt-speed \
  -I<prefix>/m68k-amigaos/DevPac/Include file.s -o file.o
```

### Source files

Assembly sources use the `.s` extension. The Makefile template assembles
every `.s` file in the project folder and links the objects together with
the C objects.

### AMMX from C

The GNU assembler of ApolloCrossDev (`m68k-amigaos-as -m68080`, which GCC
uses for inline assembly) does not know the AMMX mnemonics: `load (%a0)+,%e0`
gives "Unknown operator". GCC inline assembly therefore cannot contain AMMX
mnemonics. Two ways work:

- Write the AMMX code in a `.s` file, assemble it with vasm and link the
  object with the C objects (below).
- Assemble the AMMX lines with vasm (`-Fbin -L listing.txt`), and put the
  words of the listing into the C source as `.short` data in inline assembly.
  Keep the mnemonic next to each word as a comment. Fix the registers the
  words use with register variables:

```c
// kb:compile
void copy8(const void *src, void *dst)
{
    register const void *a0 __asm("a0") = src;
    register void *a1 __asm("a1") = dst;
    __asm volatile(
        ".short 0xfe10,0x0801\n"   /* load (a0),e0  (vasm -m68080) */
        ".short 0xfe11,0x8004\n"   /* store e0,(a1) */
        : : "a"(a0), "a"(a1) : "memory");
}
```

### Linking with C

Symbols called from C need a leading underscore and an `xdef`:

```asm
; kb:compile
	section	code,code
	xdef	_my_function
_my_function:
	moveq	#0,d0
	rts
```

## Differences from AmigaOS / AROS / 68060

- DO use `vasmm68k_mot` for 68080 assembly. The GNU assembler
  (`m68k-amigaos-as -m68080`) rejects the AMMX mnemonics, so neither it nor
  GCC inline assembly can assemble AMMX (see "AMMX from C").
- DON'T use `-m68060` or lower. Without `-m68080` or a `machine ac68080`
  line, 68080 and AMMX instructions are rejected.
- With `-m68080`, vasm rewrites absolute destinations into PC-relative ones
  and encodes some 68080 forms wrongly (BANK single operands, AMMX
  PC-relative sources). See [vasm-68080-encoding-issues.md](pitfalls/vasm-68080-encoding-issues.md).

## Do / Don't

- DO use Motorola syntax.
- DO pass `-m68080`, or start the source with `machine ac68080`, so 68080
  instructions are accepted.
- DO write `load.q`, or put a `section` or `machine ac68080` line first: a
  bare `load` before any of them is vasm's LOAD directive, and the
  instruction is silently left out (see
  [vasm-bare-load-directive.md](pitfalls/vasm-bare-load-directive.md)).
- DO check the listing of code that writes to labels after a
  full-extension-format source, or address such destinations through a
  register.
- DO write the word immediate of `moviw.l`, `addiw.l` and `cmpiw.l` as the
  signed value it stands for: `moviw.l #-32477,d0` or
  `moviw.l #$FFFF8123,d0`, not `#$8123`. vasm encodes all three the same
  (`$303D 8123`), but warns about `#$8123` ("using signed operand as
  unsigned", warning 2028).
- DON'T invent AMMX mnemonics. Check `core/cpu-68080/`, or the `AMMX` folder
  in ApolloCrossDev `Docs/`.
