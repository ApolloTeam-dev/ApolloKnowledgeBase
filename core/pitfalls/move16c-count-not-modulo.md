---
title: MOVE16C needs a count of 0 to 15, not the full length
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [source-code]
components: [cpu-68080]
applies_to:
  core: "Core 12969"
  os: [any]
tags: [68080, move16c, copy, memcpy, count]
related:
  - core/cpu-68080/prm/integer/move16c.md
  - core/cpu-68080/prm/integer/move16cbm-wm.md
  - lessons/2026-12-apolloos-r10-move16c.md
sources:
  - "TuKo (ApolloTeam), report to WDrijver 2026-12-27: ApolloROM R9.9.15-beta on an A6000 with SVN core r12991 stops with a yellow screen; simulated forward loop on r12989 and r12991"
  - "ApolloOS R10 PR 213 (WDrijver/ApolloOS-R10-Dev), 2026-12-27: every MOVE16C count reduced to 0-15; DEV test on Core 12979, 0 errors in 328,224 copy cases"
---

## Symptom

- A copy or fill that ends with `MOVE16C` writes up to 16 bytes past its
  end: 32 bytes instead of 17, for example.
- ApolloOS R9.9.15-beta and R9.9.16-beta stop with a yellow screen on SVN
  core r12991, while they run on Core 12969 and 12979.

## Cause

The PRM pages for `MOVE16C` and `MOVE16C.bm/.wm` say the count register is
taken modulo 16. Code therefore passed the full byte length and let the
core use the low 4 bits. From SVN core r12991 a count above 15 copies 16
bytes (TuKo, 2026-12-27). The PRM pages have not been updated yet.

## Wrong

```asm
; after the 16-byte loop: d0 = total length
        dc.w    $04D0,$0411     ; move16c d0,(a0),(a1): wrong from r12991
```

## Right

DO pass only the rest, 0 to 15. It costs two instructions and is right on
every core that has `MOVE16C`:

```asm
; after the 16-byte loop: d0 = total length, d1 free
        moveq   #15,d1
        and.l   d0,d1
        dc.w    $04D0,$1411     ; move16c d1,(a0),(a1)
```

- DO the same for fills from a V register and for `MOVE16C.bm/.wm`.
- DO keep relying on a count of 0 writing nothing: ApolloLib and R10 do.
- DON'T pass a length that can be above 15, also not with the upper bits
  "ignored".
