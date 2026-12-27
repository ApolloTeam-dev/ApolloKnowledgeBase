---
title: The ALU-to-EA bubble
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, pipeline, addressing, latency, index]
related:
  - core/cpu-68080/pipeline-15-stages.md
  - core/cpu-68080/pipeline-15-stages.md
  - core/best-practices/close-loops-with-dbra.md
  - core/best-practices/pointers-and-indexes-in-address-registers.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rules 2-3) and 2.5"
  - "Gunnar (core developer), Simply 68080 coding guidelines, draft (2026-11-03)"
  - "Gunnar (core developer), answers to questions on the guidelines, 2026-11-03"
  - "Gunnar (core developer), Simply 68080 coding guidelines, coding.txt retrieved 2026-12-04 (core/cpu-68080/coding-guidelines.md), rule 6"
  - "Gunnar (core developer), answers to Willem's questions on the coding guidelines, 2026-12-11 (relayed by WDrijver), answer 1"
---

## Symptom

Code that computes an index or address in a data register and uses it right
away runs about 2 cycles slower per use than expected (G, official), and the instructions
paired with it wait too. It is the most common hidden cost on the 68080.

## Cause

The EA unit owns the address registers and computes addresses at stage 8;
the ALU owns the data registers and delivers its result at stage 11/12. A Dn
written by any instruction and then used for addressing arrives 3–4 stages
too late. EA to EA and ALU to ALU have no latency.

- Producers that cause it: add, moveq, `move.l Dn,Dn`, a load into Dn,
  bfextu, any write to Dn.
- A load into an An that is then used for addressing has the same cost
  (G, guidelines rule 6): `move.l (a0),a2` followed by `move.l (a2),d1`
  takes 4 cycles instead of 2.
- Consumers that suffer: indexed loads, `lea (An,Dn)`, `move.l Dn,An`, a `*4`
  scaled index, the Dn offset of a memory bitfield.

## Wrong

```asm
loop:
    addq.l  #4,d0           ; ALU writes d0 ...
    move.l  (a0,d0.l),d1    ; ... EA needs d0 now: bubble
    add.l   d1,d2
    dbra    d7,loop
```

## Right

Keep pointers and counters that drive addressing in An, and update them with
`addq`/`subq`/`lea`/`adda`, or walk memory with `(An)+`:

```asm
loop:
    move.l  (a0)+,d1        ; address register updated in the EA unit
    add.l   d1,d2
    dbra    d7,loop
```

Other fixes:

- Avoid a data register as index altogether: "Avoid using DataRegister for
  INDEX!!!" (G, 2026-12-11, see
  [pointers-and-indexes-in-address-registers.md](../best-practices/pointers-and-indexes-in-address-registers.md)).
- Keep every register of an indexed mode `(d8,An,Xn)` updated by the EA
  unit: then the mode is safe and good (G). Use an address register as the
  index counter and step it with `addq`, `adda` or `lea`.
- Write `clr.l (a0)+`, or use `(a0,a1)` + `addq.l #4,a1`.
- Compute offsets well before use (at least 2 cycles; up to 12 instructions
  on a core with 3 pipes and fusing, G), or have the caller pass ready-made
  pointers loaded straight into An.
- Test an An with `tst.l An` or `move.l An,Dn`.

## Detection

Look for a Dn written by an ALU instruction and used as an index, base or
bitfield offset within the next few instructions.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| ALU to EA costs a bubble of 2 cycles | (official) PRM pipeline page | any | Manual |
| A Dn written 3 cycles before the EA use gives a 2-cycle bubble; future cores may make it longer, so always avoid it | (G) | any | Statement, 2026-11-03 |
| A load into An used right after for addressing: 4 cycles instead of 2 | (G) | any | Coding guidelines, rule 6 |
| Use An for pointers and indexes; avoid Dn as index | (G) | any | Statement, 2026-12-11 |
| An indexed mode is safe when the ALU last changed its registers 2 cycles ago (up to 12 instructions on a core with 3 pipes and fusing) | (G) | any | Coding guidelines, rule 6 |
