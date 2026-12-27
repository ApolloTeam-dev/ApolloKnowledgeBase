---
title: Trace mode does not exist in the regular cores
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: alpha-beta
  os: [any]
confirmed_on: "Core 12991"
tags: [68080, trace, t1, debugging, single-step, debugger, breakpoint, exception]
related:
  - core/cpu-68080/prm/programming-model.md
sources:
  - "Gunnar (core developer): trace mode is not supported in regular development cores, only in a specially compiled trace-enabled core, relayed by WDrijver, 2026-12-06"
---

## Symptom

- A debugger that sets the trace bit (SR bit 15, T1) does not stop: the program runs
  on at full speed.
- A handler on the trace vector (vector 9, VBR + `$24`) is never called.

## Cause

Trace mode is not built into the regular cores. It exists only in a specially
compiled trace-enabled core (G, 2026-12-06).

## Wrong

```asm
    or.w    #$8000,(sp)         ; set T1 in the stacked SR
    rte                         ; no trace exception follows
```

## Right

Step with temporary breakpoints: put ILLEGAL on the next instruction, and put the
original word back afterwards.

```asm
    move.w  (a0),d0             ; a0 = the address to stop at; save the word
    move.w  #$4afc,(a0)         ; ILLEGAL; flush the caches (CacheClearU) after this
```

For real trace, ask the core developer for a trace-enabled core.

## Detection

Run a short traced loop with a counting handler on vector 9. Zero exceptions means
that the core has no trace mode.

## Evidence

| Claim | Source |
|---|---|
| No trace mode in regular cores | (G, 2026-12-06) |
