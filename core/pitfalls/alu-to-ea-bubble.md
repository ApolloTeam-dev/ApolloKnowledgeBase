---
title: "Address registers that depend on an ALU result or a load: the ALU-to-EA bubble"
type: pitfall
owner: TuKo1982
status: draft
origin: ai-assisted
basis: [core-developer, measured]
measured_on: "Core 13083"
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, pipeline, addressing, latency, index]
related:
  - core/cpu-68080/execution-units.md
  - core/best-practices/pointers-and-indexes-in-address-registers.md
  - core/best-practices/close-loops-with-dbra.md
sources:
  - "Gunnar (core developer), Simply 68080 coding guidelines (core/cpu-68080/coding-guidelines.md)"
  - "Gunnar (core developer), answers to Willem's questions on the coding guidelines, 2026-12-11 (relayed by WDrijver)"
  - "Cycle and result tests on a V4 UniCorn, core 13083, cycle counter CCC, 2026-12-31"
---

## Symptom

Code that computes an index or a pointer and uses it right away in an address runs
at half speed: 4 cycles instead of 2 (G).

## Cause

The EA units compute addresses before the ALUs and the data cache deliver their
results. The address has to wait (G):

- a data register that the ALU has just written, used as an index;
- an address register that has just been loaded from memory, used as a pointer.

## Wrong

```asm
    addq.l  #1,d0
    move.l  (a0,d0.l),d1    ; waits for the ALU

    move.l  (a0),a2
    move.l  (a2),d1         ; waits for the data cache
```

## Right

- Walk memory with `(An)+`, or keep the index in an address register and step it
  with `addq`, `adda` or `lea`. The EA unit does that itself:

```asm
    addq.l  #1,a1
    move.l  (a0,a1.l),d1    ; no waiting
```

- When an index must come from the ALU, leave at least 2 cycles between the last
  change and the address. That can be up to 12 instructions, as a cycle holds up to
  6 (G). Put other work there.

## Detection

Look for a data register that is written and then used inside `( )` within the next
few instructions, and for a pointer that is loaded and used at once.

## Evidence

| Claim | Source |
|---|---|
| 4 cycles instead of 2, for both cases | (G) coding guidelines, rule 6 |
| Safe when the last ALU change was 2 cycles ago | (G) coding guidelines, rule 6 |
| Avoid a data register as index | (G, 2026-12-11) |
| A loop with `and.l d2,d3` and `move.l (a0,d3.l),d1` takes 5 cycles per turn, also with 1 or 3 independent instructions between them | (M), Core 13083, cycle counter |
| A loop that loads A1 and reads `(a1)` takes 4 cycles per turn; with `addq.l #4,a1` instead of the load it takes 2 | (M), Core 13083, cycle counter |
