---
title: Only one TOUCH form is valid
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [core-developer, official]
components: [cpu-68080]
applies_to:
  core: "Core 12841"
  os: [any]
tags: [68080, touch, prefetch, cache, encoding]
related:
  - core/cpu-68080/prm/integer/touch.md
  - core/best-practices/memory-access-patterns.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 5.2 and 12"
  - "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods for development Core 12889, from http://www.apollo-core.com/ALPHA/decoder_cpu.ods, retrieved 2026-12-05"
---

On development Core 12889 TOUCH is not implemented: the core developer's
decoder sheet marks both forms planned (G, [decoder/int-e-f.md](../cpu-68080/decoder/int-e-f.md)).
What follows applies to the cores that have it.

## Symptom

A `touch` written in any form other than the 2-word `(An,Xn)` brief
extension does not do what the PRM describes.

## Cause

- The only valid form is the 2-word `(An,Xn)` brief extension (G).
- The PRM allows only mode 6 with a brief extension and no multiplier
  (official).

## Wrong

```asm
; kb:no-assemble vasm rejects this form
    touch   (a0)            ; not mode 6 with a brief extension
```

## Right

Use `touch d8(An,Xn)`, with the index in an address register (G, 2026-12-11):

```asm
    touch   0(a1,a2.l)      ; 2-word brief extension, index in An
    ; ... other work ...
    move.b  0(a1,a2.l),d2
```

## Detection

Search for `touch (An)` or full-extension `touch` forms.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| Only mode 6, brief extension, no multiplier | (official) PRM, TOUCH page | any | Manual |
| Only the 2-word `(An,Xn)` brief extension is valid | (G) | Core 12841 | Statement |
| Both TOUCH forms planned, not implemented | (G) decoder sheet | Core 12889 | Sheet |
