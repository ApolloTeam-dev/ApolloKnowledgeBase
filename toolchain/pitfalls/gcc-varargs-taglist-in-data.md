---
title: A constant tag list in a varargs call goes to writable .data and is copied at every call
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [source-code, other]
components: [toolchain, libraries]
applies_to:
  core: "any"
  os: [any]
tags: [gcc, taglist, varargs, data-section, resident, library]
related:
  - toolchain/c-compiler-options.md
sources:
  - "Flype44, a report that constant tag lists of inline varargs calls end up in .data, the hypothesis; checked by WDrijver 2026-12-06"
  - "WDrijver, -S output of ApolloCrossDev GCC-6.50-Dev (install of 2026-11-25) with the NDK 3.2 inline headers, 2026-12-06"
---

## Symptom

A program or library that should have no writable data section has one, or
its `.data` grows by 4 bytes per tag for every `...Tags()` call with constant
values (`OpenWindowTags()`, `AllocDosObjectTags()` and the like).

## Cause

The inline `...Tags()` macros of the NDK 3.2 headers build the tag list as an
array on the stack. When all tags are constants, GCC 6.5 keeps the array as an
initialised object in `.data` (writable, not `.rodata` or the code section)
and copies it to the stack at every call (one `move.l` per long). CI checks
this:

```c
// kb:compile
// kb:expect .data
// kb:expect .long -2147483546
#include <exec/types.h>
#include <intuition/intuition.h>
#include <proto/intuition.h>

struct Window *open_small(void)
{
    return OpenWindowTags(NULL, WA_Width, 100, WA_Height, 50, TAG_DONE);
}
```

`-2147483546` is `WA_Width` (`0x80000066`).

## Wrong

Assuming that code with only constant tag lists has no `.data` section, in
code built for a setting where a data section is a problem: a pure
(residentable) program that must not depend on writable globals, or a
library or ROM module whose data is reached through a base register that is
not always set up.

## Right

Where a data section matters, fill the tag array in code and call the
non-varargs form:

```c
#include <exec/types.h>
#include <intuition/intuition.h>
#include <proto/intuition.h>

struct Window *open_small(void)
{
    struct TagItem tags[3];
    tags[0].ti_Tag = WA_Width;  tags[0].ti_Data = 100;
    tags[1].ti_Tag = WA_Height; tags[1].ti_Data = 50;
    tags[2].ti_Tag = TAG_DONE;  tags[2].ti_Data = 0;
    return OpenWindowTagList(NULL, tags);
}
```

Elsewhere the `.data` copy is harmless: the list is only read.

## Detection

- `m68k-amigaos-objdump -h program` (or `-S` output): a `.data` section in
  code that should not have one.
- In `-S` output, a block of `.long` tag values in `.data` followed by a
  copy loop before a library call.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| The constant tag list of `OpenWindowTags()` is a 20-byte object in `.data`, copied to the stack before the call | CI, (SRC) compiler output | any (compiler output) | `kb:compile` block in Cause; `-S` of the same function |
| That this breaks pure programs or base-relative libraries was not tested | - | - | the Wrong section names where to check, not a measured failure |
