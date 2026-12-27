---
title: In an AmigaDOS Shell line, a semicolon starts a comment
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured]
measured_on: "Core 12900"
components: [commands, general]
applies_to:
  core: "any"
  os: [apolloos-r10, amigaos-3.9, amigaos-3.2]
  mode: [os-friendly]
tags: [shell, amigados, semicolon, comment, remote-testing, local-transport, scripts]
related:
  - os/best-practices/test-roms-and-boot-files-with-fallback.md
sources:
  - "Project lesson 2026-12-apolloos-r10-rad"
  - "Measured on the ApolloOS-R10-Dev test V4 (DEV, Core 12900), 2026-12-15"
---

## Symptom

A command line sent to a V4 Shell, for example over the local transport,
does only part of its work and reports no error:

```text
makedir SYS:Backup ; rename DEVS:DOSDrivers/RAD SYS:Backup/RAD
```

Only `makedir` runs. The `rename` is silently skipped and the return code is
0. (M, 2026-12-15) On the ApolloOS-R10-Dev test V4 this left a mountlist on
the card that the flash ROM could not handle, and the next boot stopped at a
requester that needed a hand click.

## Cause

In the AmigaDOS Shell, `;` starts a comment: everything after it on the
line is ignored. It is not a command separator as in a Unix shell. This is
the same on AmigaOS and ApolloOS.

## What to do

- Send one command per line, or put the commands in a script file and run
  it with `Execute`.
- Check the result of each step, not only the return code: `List` the
  target, compare a checksum, test that the old file is gone.
- In tools that build Shell lines on the host, refuse a `;` outside quotes,
  or split the line into separate commands.
