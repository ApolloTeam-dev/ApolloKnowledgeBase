---
title: libnix ignores `unsigned long __stack`
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, source-code, other]
measured_on: "Core 12893"
components: [toolchain, libraries]
applies_to:
  core: "any"
  os: [any]
tags: [libnix, stack, __stack, startup]
related:
  - toolchain/c-compiler-options.md
sources:
  - "Flype44, a report that libnix does not honour __stack, the hypothesis; checked by WDrijver 2026-12-06"
  - "WDrijver, m68k-amigaos-nm of libnix (ApolloCrossDev GCC-6.50-Dev, install of 2026-11-25) and a test program run on a V4 Unicorn with Core 12893 under ApolloOS, 2026-12-06"
---

## Symptom

A program that defines `unsigned long __stack = 200000;` to get a larger stack
still runs with the stack of the shell that started it, and overflows it.

## Cause

Some Amiga C runtimes read a `__stack` variable at start-up and enlarge the
stack. libnix, the default runtime of ApolloCrossDev (`-noixemul`), does not:
neither its start-up code (`ncrt0.o`) nor `libnix.a` refers to `___stack`
(SRC). The variable is ordinary data.

## Wrong

```c
unsigned long __stack = 200000;     /* has no effect with libnix */

int main(void)
{
    char big[100000];               /* overflows a 4 KB or 8 KB shell stack */
    big[0] = 0;
    return big[0];
}
```

## Right

- Set the stack where the program is started: the `Stack` command in the
  shell or script that runs it, or the stack field of its icon.
- Or keep large data off the stack: allocate it (`AllocVec()`, `malloc()`)
  or make it `static`.

## Detection

Print the task's stack size at start (`tc_SPUpper - tc_SPLower` of
`FindTask(NULL)`) in a test build, with and without `__stack`.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| libnix's `ncrt0.o` and `libnix.a` do not refer to `___stack` | (SRC) | any | `m68k-amigaos-nm`, GCC-6.50-Dev libnix |
| The same stack size with and without `__stack = 200000` | (M) | Core 12893 | test program printing `tc_SPUpper - tc_SPLower`, V4 Unicorn under ApolloOS, 2026-12-06 |
