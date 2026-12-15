---
title: "AROSTCP send speed on the V4: per-packet costs, task priorities, and a build that ignores header changes"
type: lesson
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code]
measured_on: "Core 12900"
components: [devs, libraries, toolchain, cpu-68080]
applies_to:
  core: "Core 12900"
  os: [apolloos-r10]
  mode: [os-friendly]
  board: [v4-unicorn]
tags: [arostcp, v4net, network, tcp, performance, build, stale-objects, ccc]
related: [os/pitfalls/v4net-full-size-frames-lost.md, core/cpu-68080/performance-counters.md]
sources:
  - "WDrijver/ApolloOS-R10-Dev PR 76 (AROSTCP send path, merged 2026-12-15)"
  - "ApolloTeam-dev/V4Net PR 7 (v4net.device 3.3 TX pump, draft)"
  - "V4Net tests/nettest.py full runs on DEV, 2026-12-14 and 2026-12-15"
  - "lwip-amiga 1.9 on Coffin R66 (V4 Standalone) as the reference"
---

## Project

ApolloOS-R10-Dev, AROSTCP (the AmiTCP-derived stack shipped with ApolloOS
R10), together with v4net.device (ApolloTeam-dev/V4Net). One night,
2026-12-14 to 2026-12-15, on DEV: a V4 UniCorn with Core 12900. The goal
was to bring AROSTCP's TCP send speed up to lwip-amiga's. AROSTCP sent
4.3 MB/s; lwip-amiga sent 9.1 MB/s on the same driver family.

## What went well

- **Cycle counters found the costs.** We read the 68080 clock-cycle
  counter (CCC, `movec` $809, see core/cpu-68080/performance-counters.md)
  at the entry and exit of the hot routines (sosend, tcp_output,
  ip_output, if_output, sana_poll, BeginIO and others). The sums sat in a
  global array, and a temporary build read them from the PC while the
  benchmark ran. A ring of timestamped events (task, event number) then
  showed where the wire went idle. Neither probe changed the behaviour
  noticeably.
- **The fixes and what they gave** (32 MB TCP send to a Mac, 32 KB
  writes):
  - `GetSysTime()` ran for every packet; it cost about 20 µs each time.
    We removed it.
  - `sana_output` dropped packets with ENOBUFS when all 16 SANA-II write
    requests were out, and TCP then quenched the connection. Packets now
    wait in `if_snd`.
  - With TCP_NODELAY, every 2 KB mbuf cluster went out as two segments
    (1452 + 596 bytes). `sosend` now tells TCP that more data follows,
    as FreeBSD's `PRUS_MORETOCOME` does.
  - The packet-filter hook `pfil_run_hooks` ran `sprintf()` and took a
    semaphore for every packet in and out, even with no filter
    installed. An empty-list check fixed it; this was worth about
    2000 cycles per packet.
  - v4net.device 3.3 sends a frame from BeginIO when the TX FIFO has
    room right now (TX pump).
  - Result: send went from 4.3 to 8.7 MB/s and receive from 8.6 to
    11.5 MB/s. The full nettest suite passed with 0 bad data.

## What went wrong

- **The AROSTCP build ignores header changes.** Its objects do not
  depend on its headers. We changed `api/amiga_api.h` for an experiment
  and later reverted it. About 16 objects still held the experiment, and
  every following "clean" build linked them in.

  For about an hour, the measurements said that a correct fix made
  AROSTCP slower (5.6 instead of 9.2 MB/s). The real cause only showed
  when a source-identical build gave a different binary size.

  Fix: after any header change, delete
  `build/obj/sys/System/Network/AROSTCP` before building.
- **One driver change was good for send and bad for receive.** The TX
  pump first sent every frame from BeginIO, ACKs too. That cut 4 KB TCP
  receive from 11.6 to 4.6 MB/s. The quick send benchmark could not show
  this; only the full suite (1 KB to 32 KB, both directions) caught it.
  The pump now sends only frames of 512 bytes or more.
- AmiTCP raises a task that calls into the library to the stack's own
  priority (5, `ObtainSyscallSemaphore`). The driver's ServerTask runs at
  4, so it cannot run while the stack or the sender work. Changing task
  priorities did not help (3.3 to 5.9 MB/s in every variant). Letting
  the caller send directly did help.

## What the AI got wrong

- **It trusted an incremental build after a header change.** It took
  "clean build is slower than the profiling build" as a timing or
  scheduling effect, and spent time on code layout and BSS padding. It
  should have checked first that both binaries came from the same
  objects. Same source with a different size means stale objects.
- **It measured one direction only.** It optimised the send path with
  the send benchmark alone and declared a driver change good. The
  receive regression only appeared in the full suite.
- It first suspected an OS scheduler bug when the driver task did not
  run. The ready list showed a pri-5 task ahead of it: the application,
  raised by AROSTCP's library-call boost. That is an AmiTCP design
  choice, not a scheduler fault.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| A source-identical AROSTCP built after a reverted header change gave 5.6 MB/s; after deleting the AROSTCP objects, 9.2 MB/s | (M) 2026-12-15 | Core 12900 | 32 MB TCP send, 32 KB writes; binary sizes 182164 vs 176028 bytes from the same sources |
| `pfil_run_hooks` costs about 2000 cycles per packet with no filter installed | (M) 2026-12-15, (SRC) net/pfil.c | Core 12900 | CCC around ip_output: 7161 cycles per call, about 5100 after the empty-list check |
| TX pump on all frames: 4 KB receive 11.6 -> 4.6 MB/s; data frames only (>= 512 bytes): 11.2 MB/s | (M) 2026-12-15 | Core 12900 | nettest.py full and quick runs, v4net 3.2 vs 3.3 builds |
| Send 4.3 -> 8.7 MB/s, receive 8.6 -> 11.5 MB/s, 0 bad data | (M) 2026-12-15 | Core 12900 | nettest.py --full, DEV (UniCorn), AROSTCP from R10-Dev PR 76 + v4net 3.3 |
| The library-call boost raises the caller to AROSTCP's priority | (SRC) api/amiga_api.h, ObtainSyscallSemaphore | any | source reading; ready-list dump in the trace build |

## Candidates for distillation

- `toolchain/pitfalls/` (or the ApolloOS build notes): an incremental
  AROS/ApolloOS build may not track header dependencies. Delete the
  module's object folder after a header change, and suspect stale objects
  when the same source gives a different binary size.
- `os/pitfalls/`: AmiTCP/AROSTCP raises callers to the stack's priority.
  A SANA-II driver task below that priority is starved while the stack
  works, so drivers should be able to send from the caller's context.
- `guides/` (performance measurement): CCC entry/exit counters read live
  from the PC, plus an event ring, as a method for profiling a system
  task on the V4. Benchmark both directions and several buffer sizes
  before calling a driver change good.
