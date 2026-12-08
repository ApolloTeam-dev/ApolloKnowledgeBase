---
title: Every pthread loses its stack on ApolloOS (libpthread's NP_Input and AROS dos)
type: pitfall
owner: slaapliedje
status: draft
origin: ai-assisted
basis: [measured, source-code]
measured_on: "Core 12846"
components: [libraries, toolchain]
applies_to:
  core: "any"
  os: [apolloos-r10]
  mode: [os-friendly]
  board: [any]
tags: [pthread, threads, memory-leak, createnewproc, np-input, np-closeinput, aros, dos]
related:
  - os/pitfalls/background-process-leaks-memory.md
sources:
  - "VCMI port for the V4 (Heroes III engine), commits 49be99e and 646af55, 2026-12-07: smoke/threadleak.c, smoke/allocspy.c, smoke/pthread_closeinput.c"
  - "(SRC) AmigaPorts/aros-stuff pthreads/pthread_thread.c, commit 10a3e26 (pthread_create, StarterFunc); fix proposed in github.com/AmigaPorts/aros-stuff/pull/24"
  - "(SRC) ApolloOS master d084274, rom/dos/createnewproc.c (DosEntry); AROS commit c180940c (svn r44139, 2012)"
---

## Symptom

A program built with libpthread loses the whole stack of every thread it
starts on ApolloOS, plus the process structures (about 1 KB more). The
memory stays lost after the program exits, until reboot. A program that
starts threads often runs the machine out of memory and freezes it.
VCMI lost 1 MB every 5 seconds and froze after about a minute.

The same program frees everything on CoffinOS (AmigaOS 3.x).

Measured on ApolloOS R9.5 with core 12846. R10 was not checked: see the
Cause section for what to look for.

## Cause

libpthread (AmigaPorts/aros-stuff, shipped with the m68k-amigaos-gcc
toolchains) uses the new process's input stream to pass the child its
thread id. `pthread_create` passes the id in `NP_Input`, and `StarterFunc`
reads `pr_CIS` and then sets it to 0. It does not pass `NP_CloseInput`,
which defaults to TRUE.

- **AmigaOS 3.x** closes `pr_CIS` as it is when the process ends: 0, so
  nothing is closed.
- **AROS dos, and so ApolloOS**, closes the value `pr_CIS` held *before*
  the process's code ran (`DosEntry` in `rom/dos/createnewproc.c`,
  `cis = me->pr_CIS` and later `Close(cis)`; AROS changed it to work this
  way in 2012). So it calls `Close()` on the thread id. With id 1,
  `BADDR(1)` is address 4. After that call the ended process's memory is
  never freed: most likely the process hangs inside `Close()`, but only
  the lost memory was observed.

Newer AROS checks the handle with `streamSane()` before closing it. That
check would not catch this case, because address 4 is valid memory.

## Wrong

```c
/* aros-stuff pthread_thread.c, pthread_create */
inf->task = (struct Task *)CreateNewProcTags(NP_Entry, (IPTR)StarterFunc,
        NP_StackSize, inf->attr.stacksize,
        NP_Input, (IPTR)threadnew,      /* not a file: the child clears pr_CIS */
        NP_Name, (IPTR)name, TAG_DONE);
```

## Right

```c
inf->task = (struct Task *)CreateNewProcTags(NP_Entry, (IPTR)StarterFunc,
        NP_StackSize, inf->attr.stacksize,
        NP_CloseInput, FALSE,           /* dos must not close the "handle" */
        NP_Input, (IPTR)threadnew,
        NP_Name, (IPTR)name, TAG_DONE);
```

Until libpthread carries this, build it yourself from aros-stuff with the
line added and link it ahead of the toolchain's copy (the VCMI port does
this in `deps/build-deps.sh`, step `pthread`). The same rule applies to
your own `CreateNewProc` calls: whatever you pass in `NP_Input`,
`NP_Output` or `NP_Error` that is not a real file needs
`NP_CloseInput` / `NP_CloseOutput` / `NP_CloseError` set to FALSE.

## Detection

Start and join three threads with a 1 MB stack and print
`AvailMem(MEMF_ANY)` against the start after each one. Wait a few ticks
after each join, because the thread is still exiting when join returns.
A loss of about 1 MB per thread means the bug. 0 means a fixed
libpthread.

### How it was found

1. **Symptom.** The VCMI port froze ApolloOS about a minute into the main
   menu. `Avail`, sampled over the remote shell, showed free memory
   falling by 1 MB every 5 seconds. CoffinOS showed no loss.
2. **Not the program's own heap.** VCMI's allocator logged no new heap
   pieces while the memory went, so the loss was in system allocations.
3. **Who allocates.** A small tool (the VCMI port's `smoke/allocspy.c`)
   patches exec's `AllocMem`, `FreeMem`, `AllocVec` and `FreeVec` with
   `SetFunction`. It keeps every live block with its caller's return
   address, and maps each address to the ROM module it lies in. Running
   for 20 seconds, it showed dos.library (inside `CreateNewProc`)
   allocating 1 MB for VCMI's main task every 5 seconds, never freed. The
   cause was VCMI starting a short-lived worker thread every 5 seconds,
   with a 1 MB stack.
4. **Narrowing down.** A test program started processes in three ways
   on ApolloOS:
   - a plain `CreateNewProc` with a 1 MB stack freed everything;
   - the same with `NP_Input` set to a small number, and the child
     clearing `pr_CIS` (what `pthread_create` does), lost 1 MB per
     process;
   - adding `NP_CloseInput, FALSE` freed everything again.
5. **Why.** `DosEntry` in AROS dos closes the input handle it saved
   before the process ran.

### How it was fixed

libpthread was built from aros-stuff with the one tag added and linked
into VCMI ahead of the toolchain's copy. The example above then prints
0 0 0. VCMI ran 4 minutes in the ApolloOS menu with flat memory and no
freeze, and CoffinOS behaved as before. The fix is proposed upstream as
AmigaPorts/aros-stuff pull request 24.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| A pthread with a 1 MB stack loses 1050152 bytes on ApolloOS R9.5, joined or detached; the loss stays after the program exits | (M) | 12846 | smoke/threadleak.c, `AvailMem` after each thread |
| A plain CreateNewProc with NP_StackSize 1 MB frees everything; the same with NP_Input set to a small number loses 1 MB per process; adding NP_CloseInput FALSE frees everything | (M) | 12846 | smoke/threadleak.c modes proc, procinput, procinputnc |
| libpthread rebuilt with NP_CloseInput FALSE: 0 bytes lost per thread on ApolloOS R9.5 and on CoffinOS r65 | (M) | 12846 | smoke/threadleak.c and smoke/pthread_closeinput.c |
| VCMI on ApolloOS lost 2.1 MB per 10 s and froze; with the fixed libpthread, memory stayed flat for 4 minutes | (M) | 12846 | `Avail` sampled every 10-15 s over rsh |
| AROS dos closes the input saved before the entry ran | (SRC) | any | ApolloOS master d084274 rom/dos/createnewproc.c DosEntry; AROS c180940c |
| libpthread passes the id in NP_Input without NP_CloseInput | (SRC) | any | aros-stuff 10a3e26 pthread_thread.c |
