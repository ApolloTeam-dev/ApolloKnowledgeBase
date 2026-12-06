---
title: Regular development cores have no trace mode
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer, measured, official, other]
measured_on: "Core 12893"
components: [cpu-68080]
applies_to:
  core: "Core 12893"
  os: [any]
tags: [68080, trace, t1, debugging, single-step, debugger, breakpoint, exception]
related:
  - core/cpu-68080/prm/trace.md
  - core/cpu-68080/prm/apollo-bit.md
sources:
  - "Gunnar (core developer): trace mode is not supported in regular development cores, only in a specially compiled trace-enabled core, relayed by WDrijver, 2026-12-06"
  - "ApolloOS-Port test/tools/TraceStore.c (ad427634), V4 Unicorn, Core 12893, ApolloOS R9.9-RC04, 2026-12-06"
  - "Apollo 68080 Programmer's Reference Manual, trace support (core/cpu-68080/prm/trace.md)"
  - "Flype44, notes from his V4 debugging work (hypothesis on stores lost under trace, checked here), 2026-11/12"
---

## Symptom

- A debugger or single-stepper that sets SR bit 15 (T1) does nothing: the
  program runs on at full speed, no trace exception arrives, no step stops.
- A handler on the trace vector (vector 9, VBR + `$24`) is never called,
  although T1 is set and stays set.

## Cause

Trace mode is not built into the regular development cores. It exists only
in a specially compiled "trace-enabled" core (G, 2026-12-06). The PRM page
[prm/trace.md](../cpu-68080/prm/trace.md) describes trace on the 68080 and
the instructions that do not trace as expected; on a regular core none
trace at all.

Measured on Core 12893 (M): T1 set in supervisor mode, and T1 set in the
stacked SR before an RTE to user code, gave no trace exception during 256
traced moves; vector 9 at VBR `$00000000` + `$24` was written and read
back, and T1 was still set in the stacked SR at the end. The same moves
without T1 lost no store.

## Wrong

```asm
; set T1 in the exception frame, expect a trace exception per instruction
    or.w    #$8000,(sp)         ; stacked SR: trace on any instruction
    rte                         ; regular core: no trace exception follows
```

## Right

```asm
; stop at an instruction with a breakpoint: save the word, put ILLEGAL there
    move.w  (a0),d0             ; a0 = the address to stop at
    move.w  #$4afc,(a0)         ; ILLEGAL: the illegal-instruction vector fires
                                ; there; put d0 back and flush the caches
                                ; (CacheClearU) before resuming
```

- Step by temporary breakpoints: an ILLEGAL on the instruction the
  current one leads to, the original word put back afterwards.
- For real trace, use a trace-enabled core from the core developer.

## Detection

- Before relying on trace, run a short traced loop with a counting
  handler on vector 9: zero exceptions means the core has no trace mode.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Regular development cores have no trace mode; a special trace-enabled core has | (G) 2026-12-06 | all regular cores | core developer, relayed by WDrijver |
| T1 set gives no trace exception | (M) | Core 12893 | TraceStore: vector 9 replaced by a counting handler under Disable(), 256 moves traced from user mode and from supervisor mode, 0 exceptions |
