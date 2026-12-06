---
title: C11 atomics do not link without -latomic, and libatomic uses a lock
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code, other]
measured_on: "Core 12893"
components: [toolchain]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, atomics, stdatomic, libatomic, link-error, multitasking]
related:
  - toolchain/c-compiler-options.md
sources:
  - "Flype44, a report that __atomic_fetch_add_4 is missing at link time, the hypothesis; checked by WDrijver 2026-12-06"
  - "WDrijver, ApolloCrossDev GCC-6.50-Dev (install of 2026-11-25): -S output, links with and without -latomic, m68k-amigaos-nm of libatomic.a, and a test program run on a V4 Unicorn with Core 12893 under ApolloOS, 2026-12-06"
---

## Symptom

Code that uses C11 atomics (`<stdatomic.h>`, `atomic_fetch_add()`,
`__atomic_*` builtins) compiles, but the link fails:

```text
undefined reference to `__atomic_fetch_add_4'
undefined reference to `__atomic_exchange_4'
```

## Cause

GCC 6.5 for m68k has no inline sequence for these operations and calls a
library routine for each one. libnix does not provide them; GCC's own
`libatomic.a` (in `lib/gcc/m68k-amigaos/6.5.0b`) does, but it is not linked
by default. CI checks that the operation is a call:

```c
// kb:compile
// kb:expect jsr ___atomic_fetch_add_4
int counter;
int bump(void) { return __atomic_fetch_add(&counter, 1, __ATOMIC_SEQ_CST); }
```

`libatomic.a` implements the operation as an ordinary add between
`libat_lock_n` and `libat_unlock_n`, not with `CAS` (SRC). Whether that lock
keeps two AmigaOS tasks apart was not checked.

## Wrong

```sh
m68k-amigaos-gcc -noixemul -O2 -m68080 -m68881 main.o -o program   # undefined __atomic_*
```

## Right

- Link with `-latomic` (last on the link line) when you use C11 atomics.
- For a value shared between AmigaOS tasks, don't rely on libatomic's lock:
  use `Forbid()`/`Permit()` around the update, a `SignalSemaphore`, or a
  68080 `CAS` in assembler.

## Detection

- The link error above.
- `m68k-amigaos-nm program | grep __atomic` lists the routines that came
  from libatomic.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| `__atomic_fetch_add` is a call to `___atomic_fetch_add_4` | CI | any (compiler output) | `kb:compile` block in Cause |
| Without `-latomic`: undefined `__atomic_fetch_add_4` and `__atomic_exchange_4`; with it the program links | (SRC) | any | link with GCC-6.50-Dev, both ways |
| libatomic wraps a plain add in `libat_lock_n`/`libat_unlock_n` | (SRC) | any | `m68k-amigaos-nm` and disassembly of `libatomic.a` |
| The linked program computes right in one task (fetch_add, add_fetch, exchange) | (M) | Core 12893 | test program, V4 Unicorn under ApolloOS, 2026-12-06 |
