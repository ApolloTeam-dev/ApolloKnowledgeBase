---
title: The local transport's telemetry, reading a running program's counters live
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [other]
components: [general, toolchain]
applies_to:
  core: "any"
  os: [apolloos-r10, amigaos-3.9, amigaos-3.2]
  mode: [os-friendly]
  board: [v4-unicorn]
tags: [testing, debugging, telemetry, semaphore, local-transport, remote-testing]
sources:
  - "Live, read-only check on the DEV V4 (V4 Unicorn, core 12900, ApolloOS R9.9 dev, local transport daemon 2.31.1), 2026-12-14: list, read and the built-in manual"
  - "The local transport's built-in manual (help topic 'load') and its distributed kit, 2026-12-14"
---

## Project

Apollo Projects lab, December 2026. The developer of the local transport
(the PC-to-Amiga bridge the projects use to run, test and debug on a real
V4) asked whether the agents had found its telemetry functions. They had not.

## What went well

- The capability was found in minutes by asking the daemon itself: its
  capability list names the verb TELEMETRY, and a search of its built-in
  manual finds the description. The daemon's manual is the reference, not
  memory.
- Reading it is read-only and does not stop the program: no breakpoint, no
  task stop, no serial log.

## What went wrong

- For weeks the agents saw the verb in capability and help output and never
  used it. Test programs were instead observed with screen captures, serial
  output and ad-hoc pokes, which tell far less about a running loop.
- The feature has no help topic of its own: its description lives in the
  manual's "load" topic. A lookup by its own name ("help telemetry") fails;
  a manual search for the word works.

## What the AI got wrong

- It treated the transport as a remote shell plus file copy plus debugger,
  and did not look for a way to read a program's own state while it runs.
- It did not read the whole verb list on its first contact with a newer
  daemon version.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| A program publishes a registry behind a public semaphore named `<name>.telemetry`; the transport copies the whole registry while holding that semaphore, so the snapshot is consistent and nothing in it can be freed meanwhile | (other) built-in manual, topic "load", 2026-12-14 | Core 12900 | read on DEV |
| `list [pattern]` prints one line per registry: name, address, magic, layout, generation, size, blocks; default pattern `#?.telemetry` | (other) DEV, 2026-12-14 | Core 12900 | `list`: one registry, magic `RXAG`, layout 1, size 10704 bytes, 1 block |
| `read [pattern] [file]` prints that line, the clocks (the daemon's timer, timer.device's E-clock, the board's own where it has one), one line per block (address, serial, size, task, name), then `data <n>` and the raw bytes, which only the program's own decoder understands | (other) DEV, 2026-12-14 | Core 12900 | `read`: 21332 data bytes; the raw output needs a local file or a redirect |
| `poke <name or address> <offset>=<value>[/b,/w,/l]... yes` (8 at most) writes only past the registry's 74-byte header, into its control area, under the semaphore held exclusively; it is logged and refused when the daemon is read-only | (other) built-in manual, topic "load" | any | not tried (a write) |
| The daemon never waits for the program: a semaphore held over half a second gives "busy" | (other) built-in manual; confirmed by the local transport's author, 2026-12-14 | any | not tried |
| The registry contract below (header offsets, block list, locking rules) | (other) the local transport's author, 2026-12-14 | any | given in writing; not yet tried with a program of ours |
| A test loop at task priority 0 that never waits (WaitBOVP returning at once) starved the daemon and a telemetry poke timed out; priority -1 fixed it | (other) the transport kit's AMMX tips, 2026-11-29 | Core 12870 | reported by the transport's author |
| The daemon publishes its own registry, `<daemon>.<port>.telemetry`: per-command counters, the agents connected, manual use; reset by a daemon restart | (other) DEV, 2026-12-14 | Core 12900 | `read`: command names and the agent's name visible in the data |

### The registry contract

Given by the local transport's author on 2026-12-14 (the kit's manual points to
a file the kit does not include). The daemon knows nothing else about the
program. A registry is a public, named `struct SignalSemaphore` (named
`<program>.telemetry`, added with `AddSemaphore()`), directly followed by a
header. Offsets from the semaphore, big-endian longs:

| Offset | Field | Meaning |
|---|---|---|
| +0 | `struct SignalSemaphore` | 46 bytes |
| +46 | `ULONG magic` | the program's own four-character code, its decoder's key |
| +50 | `ULONG layout` | the program's own version number of what follows |
| +54 | `ULONG generation` | changed each time a block is added or removed |
| +58 | `APTR first block` | NULL when none |
| +62 | `ULONG regsize` | size of the whole registry, semaphore included |
| +66 | `ULONG ctlofs` | offset of a control area inside the registry, 0 when none |
| +70 | `ULONG ctlsize` | its size |
| +74 | ... | the program's own data, up to regsize |

Blocks are optional: a linked list of at most 256.

| Offset | Field | Meaning |
|---|---|---|
| +0 | `APTR next` | NULL ends the list |
| +4 | `ULONG size` | the whole block, these 16 bytes included |
| +8 | `ULONG serial` | |
| +12 | `APTR task` | the task it belongs to, NULL when shared |
| +16 | ... | the program's own data |

Rules for the program: add, remove and free blocks, and call
`RemSemaphore()`, only while holding the semaphore exclusively. Counters are
aligned longs, written whole, without taking the semaphore. The PC side copies
the registry and all its blocks under the semaphore, with the clocks sampled
at the same moment; the program's own PC tool decodes the bytes by the magic.
A poke writes past the 74-byte header, for example a flag that turns a
measurement on.

## Candidates for distillation

- A new best practice, e.g. `toolchain/best-practices/live-telemetry-for-test-programs.md`:
  give V4 test programs (benchmarks, games, drivers in development) a
  `<name>.telemetry` registry with frame counts, timings and error counters
  and a small control area for tuning, and read it from the PC with the
  local transport while the program runs, instead of printf or serial
  logging, using the registry contract above. A small C header and a PC-side
  decoder template would make it a one-step addition to any project.
- A pitfall: run test loops at priority -1 so the local transport stays
  responsive; a busy loop at priority 0 starves it.
- In the agent guidance: on first contact with a daemon version, read its
  full capability list and search its manual before falling back on screen
  captures or serial logs.
