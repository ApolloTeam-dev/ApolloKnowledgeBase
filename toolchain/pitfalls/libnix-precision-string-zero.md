---
title: libnix prints nothing for %.Ns of the string "0"
type: pitfall
owner: WDrijver
status: draft
origin: ai-assisted
basis: [measured, other]
measured_on: "Core 12893"
components: [toolchain, libraries]
applies_to:
  core: "any"
  os: [any]
tags: [libnix, printf, snprintf, precision, format]
related:
  - toolchain/c-compiler-options.md
sources:
  - "Flype44, a report of this libnix printf behaviour, the hypothesis; checked by WDrijver 2026-12-06"
  - "WDrijver, test program built with ApolloCrossDev GCC-6.50-Dev and libnix (install of 2026-11-25), run on a V4 Unicorn with Core 12893 under ApolloOS, 2026-12-06"
---

## Symptom

A string printed with a precision, such as `%.20s`, disappears when the
string is exactly `"0"`: the output has nothing where the `0` should be.
Other strings, including `"00"`, `"a"` and `"-1"`, print right. Plain `%s`
prints `"0"` right.

## Cause

libnix's formatter handles a precision on `%s` wrongly for the one-character
string `"0"`: with any precision (`%.1s`, `%.5s`, `%.20s`, `%.*s`) it writes
no characters. The returned count matches what was written. Seen with
`printf` and `snprintf`.

## Wrong

```c
#include <stdio.h>

void show(const char *value)
{
    printf("[%.20s]\n", value);   /* value "0" prints "[]" */
}
```

## Right

```c
#include <stdio.h>

void show(const char *value)
{
    printf("[%s]\n", value);      /* clip long strings before, if needed */
}
```

Clip a long string yourself (copy at most N characters) and print it with
plain `%s`, or use your own formatter for fixed-width columns.

## Detection

Print a table column with a precision and a value that can be `"0"` (counters,
flags, numbers kept as text) in a test.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| `%.20s`, `%.5s`, `%.1s` and `%.*s` (3) of `"0"` print nothing; `%s` prints `0`; `"00"`, `"a"`, `"-1"`, `"0x"` print right; the count equals the length written | (M) | Core 12893 | test program with `printf` and `snprintf`, GCC-6.50-Dev and libnix, V4 Unicorn under ApolloOS, 2026-12-06 |
