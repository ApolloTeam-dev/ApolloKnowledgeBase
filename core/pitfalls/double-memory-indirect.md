---
title: Double memory indirect addressing blocks the core
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, source-code]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, addressing-modes, memory-indirect, stall, jmp, jsr, gcc]
related:
  - core/pitfalls/alu-to-ea-bubble.md
  - core/cpu-68080/execution-units.md
  - toolchain/compiler-variants.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "lvm.c of Lua compiled to assembly with GCC 6.5 (GCC-6.50-Patched, June 2026 build), -O2, 2026-11-04"
---

## Symptom

Code with the addressing modes `([bd,An],Xn,od)` or `([bd,An,Xn],od)` is very slow.

## Cause

The address itself comes from memory, so the EA unit always waits for a load. The
mode "is slow and blocks the core" (G).

`jmp` and `jsr` through this mode are the only exception: they are fine (G).

## Wrong

```asm
    move.l  ([table,a0],d0.l*4),d1
```

## Right

Load the pointer early, then use it:

```asm
    movea.l (table,a0),a1
    ; ... other work, 2 cycles or more ...
    move.l  (a1,a2.l*4),d1
```

A jump table may keep the mode:

```asm
    jmp     ([disptab,pc,d0.l*4])
```

## Detection

Search the assembly for `([`. Every hit outside `jmp` and `jsr` is a candidate.

GCC generates this mode. Lua's `lvm.c`, compiled with GCC 6.5 at `-O2`, has 110
memory indirect operands. 82 of them are allowed jumps, the others are data accesses
such as `move.l ([12,a4],164),-(sp)` (SRC). The code is correct, only slow: rewrite
such accesses in hot code.

## Evidence

| Claim | Source |
|---|---|
| The mode is slow and blocks the core; `jmp` and `jsr` are the exception | (G) coding guidelines, rules 2 and 6 |
| GCC 6.5 generates it for data accesses | (SRC) generated assembly, 2026-11-04 |
