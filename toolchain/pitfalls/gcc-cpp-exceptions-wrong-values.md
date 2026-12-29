---
title: C++ exceptions crash or give wrong doubles with an older GCC-6.50-Dev
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [source-code]
components: [toolchain]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, c++, exceptions, catch, unwinder, eh_frame, bbb, miscompile]
related:
  - toolchain/compiler-variants.md
  - toolchain/c-compiler-options.md
sources:
  - "github.com/WDrijver/ApolloCrossDev pull request #52 (merged 2026-12-29): bbb-eh-handler-live-fix.patch, libgcc-unwind-fpu-regs-fix.patch, dwarf2out-eh-frame-align-fix.patch"
---

## Symptom

A C++ program that throws and catches:

- crashes in the `catch` block;
- stops with "Program aborted" although a handler for the exception exists;
- or goes on with a wrong `double` after the `catch`.

It can come and go when unrelated code in the same file changes, or with
another optimization level. The old and the new FPU instructions have it alike.

## Cause

Three separate faults in the compiler and in libgcc (SRC):

| Fault | Effect |
|---|---|
| The bbb pass followed jumps only. It did not know that a call can go on in a handler, and deleted register loads that only the handler reads | The handler jumps through a register that was never set |
| The unwinder in libgcc wrote the saved D0/D1 of its caller to the wrong place in the stack frame, over the saved FP2-FP7 | A `double` kept in a register is wrong after the `catch` |
| The exception tables started with `.align 2`, while their length counts on a multiple of 4. When the code before them ended on 4n+2, the unwinder read two bytes too many | It looks 32 bytes too far: saved registers are missed, or no handler is found |

The third fault depends on the size of the code.

## Wrong

With an install from before 2026-12-29, at `-O2`:

```cpp
void mid(double);                   // throws

double top(double v)
{
    double a = v * 3, b = v * 5, c = v * 7;
    for (int i = 0; i < 3; i++)
        try { mid(v + i); } catch (int) { a += 1; }
    return a + b * 10 + c * 100;    // b and c can be wrong here
}
```

## Right

- Use GCC-6.50-Dev installed after pull request #52 (merged 2026-12-29). The
  source needs no change.
- Compile the C++ program **and its C++ libraries** again: objects from an
  older install keep the faults. C code is not affected.
- DON'T work around it with `-O0`, `-fbbb=-` or `-mno-new-fpu`: each leaves at
  least one of the three faults.
- DON'T combine `-mregparm` with C++ exceptions: the C++ libraries take their
  arguments on the stack.

## Detection

Compile a file with a `try`/`catch` with `-S`. An install with the fix writes
`.align 4` before `__EH_FRAME_BEGIN__`. CI checks this:

```cpp
// kb:compile
// kb:expect .align 4
// kb:expect __EH_FRAME_BEGIN__
void mid(double);

double top(double v)
{
    double a = v * 3;
    for (int i = 0; i < 3; i++)
        try { mid(v + i); } catch (int) { a += 1; }
    return a;
}
```

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| The three causes and their fixes | (SRC) | any | The patches named in `sources`, each with an example in its header |
| A fixed install aligns the tables to 4 bytes | CI | any | `kb:compile` block in Detection |
