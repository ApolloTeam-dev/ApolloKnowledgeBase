---
title: Bit-field instructions in interrupt or called code destroy the upper 32 bits of D0-D7
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [official, source-code]
components: [cpu-68080, toolchain]
applies_to:
  core: "any"
  os: [any]
tags: [68080, ammx, bitfield, bfextu, interrupt, movem, context-save, mno-bitfield, gcc]
related:
  - core/cpu-68080/prm/integer-unit.md
  - core/cpu-68080/prm/ammx-unit.md
  - core/pitfalls/fpu-47-bit-context-save.md
  - core/pitfalls/bank-prefix-pitfalls.md
sources:
  - "Apollo 68080 PRM (sources/official/AC68080PRM.odt), integer unit: registers are 64 bit, bit-field instructions extend to 64 bit"
  - "ApolloOS-Port (ApolloOS R10), arch/m68k-amiga/kernel/amiga_irq.c DECLARE_TrapCode, commits 6933f054 and 582cc44f, 2026-12-02"
  - "ApolloOS-Port docs/finding-irq-ammx-upper.md (the fault and its fix), 2026-12-02"
  - "ApolloCrossDev GCC-6.50-Dev, -O2 -m68080 with and without -mno-bitfield, test compile 2026-12-06"
---

## Symptom

AMMX code that keeps data in D0-D7 gives wrong results now and then, and
only with interrupts on: the same code is always right under `Disable()`.
`Forbid()` does not help, so it is not a task switch. Only the upper 32 bits
of a data register change; the lower 32 bits are always right.

## Cause

The 68080's D0-D7 are 64 bits wide. AMMX instructions use all 64 bits;
integer instructions use the lower 32, "so movem.l is enough to multitask
older programs. Except bitfield, that oddly extends to 64 bit for now"
(official, PRM integer unit). A bit-field instruction with a data register
destination (`bfextu`, `bfexts`, `bfffo`, `bfins` and the others) therefore
writes the whole 64-bit register.

Code that saves registers with `movem.l` saves only the lower halves. If it
then runs a bit-field instruction on a saved register, the upper half of the
interrupted (or calling) code's register is lost; `movem.l` puts back only
the lower half.

- **Interrupt code:** a handler or server that uses a bit-field instruction
  destroys the upper half of that register in whatever task it interrupted.
  In ApolloOS this was the gameport VBlank server (`bfextu` on `d2`, 50 times
  a second), the scheduler on the way out of an interrupt, and the sprite
  functions (SRC).
- **Called code:** a library function that saves `d2-d7` with `movem.l` and
  uses a bit-field instruction on one of them returns with the caller's
  upper half destroyed. The AmigaOS register convention (`d2-d7` preserved)
  covers only the lower 32 bits.
- **The compiler emits them:** GCC with `-m68080` turns ordinary C, such as
  `(v >> 25) & 1`, into `bfextu` (SRC, see below). Code built for the
  68020 or later can contain bit-field instructions without anyone writing
  one by hand. `-mno-bitfield` stops this.

## Wrong

A level 3 interrupt handler that saves 32 bits and uses a bit-field
instruction:

```asm
Level3:
    movem.l d0-d2/a0-a1,-(sp)
    bfextu  d2{25:1},d2         ; writes all 64 bits of d2
    ; ...
    movem.l (sp)+,d0-d2/a0-a1   ; restores only the lower 32 bits of d2
    rte
```

## Right

Save D0-D7 whole with AMMX stores before the handler code runs and load
them back after it, as the ApolloOS R10 interrupt entry does (SRC). AMMX
loads and `movem.l` into registers leave the condition codes alone:

```asm
Level3:
    lea     -64(sp),sp
    store   d0,(sp)
    store   d1,8(sp)
    store   d2,16(sp)
    store   d3,24(sp)
    store   d4,32(sp)
    store   d5,40(sp)
    store   d6,48(sp)
    store   d7,56(sp)
    movem.l a0-a1,-(sp)
    ; ... handler code, bit-field instructions allowed ...
    movem.l (sp)+,a0-a1
    load.q  (sp),d0
    load.q  8(sp),d1
    load.q  16(sp),d2
    load.q  24(sp),d3
    load.q  32(sp),d4
    load.q  40(sp),d5
    load.q  48(sp),d6
    load.q  56(sp),d7
    lea     64(sp),sp
    rte
```

Or keep bit-field instructions out of code that runs inside other code's
context. In C, build that code with `-mno-bitfield`:

```c
// kb:compile
// kb:expect bfextu
unsigned int bit25(unsigned int v) { return (v >> 25) & 1; }
```

```c
// kb:compile
// kb:opts -O2 -m68080 -m68881 -fomit-frame-pointer -mno-bitfield
// kb:expect-not bfextu
unsigned int bit25(unsigned int v) { return (v >> 25) & 1; }
```

- DO save D0-D7 as 64 bits in interrupt code that can run while AMMX code
  is active, or keep bit-field instructions out of it.
- DO build interrupt handlers, servers and other code that runs in a
  foreign context with `-mno-bitfield` when it is C.
- DON'T keep AMMX data in the upper half of D0-D7 across an OS or library
  call: save it to memory (`store`) first. Any function built for the
  68020+ may contain bit-field instructions.
- DON'T assume `movem.l` saves a data register on the 68080: it saves the
  lower 32 bits.

## Detection

- Disassemble interrupt handlers and servers (your own, and the OS's on
  the machine) and look for `bf` instructions with a data register
  destination.
- `-m68080` C code without `-mno-bitfield`: check the compiler output for
  `bfextu`/`bfexts`/`bfins`/`bfffo`.
- Test: load known 64-bit values into D2-D7, spin while interrupts run
  under `Forbid()`, store them back and compare, upper and lower halves
  apart; then repeat under `Disable()` as the control. A change only with
  interrupts on, only in an upper half, is this pitfall. ApolloOS-Port has
  such a test program (`test/tools/AmmxHold.c`).

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| D0-D7 are 64 bit; integer instructions use 32 bit, so `movem.l` is enough, except bit-field instructions, which extend to 64 bit | (official) | any | PRM, integer unit |
| A VBlank server's `bfextu d2` destroyed the upper half of the interrupted task's `d2`; the R10 interrupt entry now saves D0-D7 with 8 AMMX stores and loads them back | (SRC) | any | ApolloOS-Port `amiga_irq.c` `DECLARE_TrapCode`, commits 6933f054, 582cc44f |
| `-m68080` GCC emits `bfextu` for `(v >> 25) & 1`; `-mno-bitfield` emits `lsr`/`and` | (SRC) | any | GCC-6.50-Dev, `-O2 -m68080 -m68881`, the `kb:compile` blocks above |
| How often the fault hits, and the cost of the 64-bit save | Not measured on the current core | | ApolloOS-Port measured it on an older core (docs/finding-irq-ammx-upper.md); to be measured again |
