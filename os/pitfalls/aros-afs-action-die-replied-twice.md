---
title: The AROS FFS handler (afs) replies to ACTION_DIE twice and answers packets during Format
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code]
measured_on: "Core 12900"
components: [filesys, devs]
applies_to:
  core: "any"
  os: [apolloos-r10]
  mode: [os-friendly]
tags: [afs, ffs, filesystem, action-die, dismount, an-asyncpkt, format, inhibit, ramdrive]
related:
  - os/pitfalls/aros-exec-differs-for-amigaos-modules.md
sources:
  - "Project lesson 2026-12-apolloos-r10-rad"
  - "AROS upstream commit c2a7456f08 (afs: reply to ACTION_DIE once)"
  - "WDrijver/ApolloOS-R10-Dev PR 89 (afs 41.10) and PR 98 (afs 41.11), 2026-12-16"
---

## Symptom

1. A program removes a mounted FFS disk by sending `ACTION_DIE` to its
   handler. The next DOS packet raises an alert, AN_AsyncPkt ("unexpected
   DOS packet received"). Pressing Continue can hang the machine. (M,
   2026-12-15, removing a RAD: disk on ApolloOS R10)
2. During a full Format of an FFS disk, a requester "Wrong checksum on
   block N" appears. (M, 2026-12-16)

Affected: AROS-based ROMs with the older afs, including ApolloOS R9.x and
R10 before afs 41.10 (1) and 41.11 (2).

## Cause

1. Older afs replies to `ACTION_DIE` in its packet loop and once more after
   the loop. The second reply lands on the handler's own port. (SRC)
   Upstream AROS fixed it in c2a7456f08: reply once, clear `dn_Task`,
   answer the packets still queued.
2. While Format holds the volume inhibited, afs still answered other
   programs' packets, so one of them read the half-overwritten disk. The
   classic FFS answers "no disk" while a volume is inhibited.

## What to do

- Use afs 41.11 or later (ApolloOS R10 from v0.9.44).
- To dismount a disk yourself: take its DosList entry out first
  (`RemDosEntry`), then send `ACTION_DIE`; put the entry back if the
  handler refuses.
