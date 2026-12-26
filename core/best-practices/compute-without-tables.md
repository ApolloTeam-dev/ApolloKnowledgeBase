---
title: Compute with instructions, never with tables; iterate to minimal code
type: best-practice
owner: WDrijver
status: draft
origin: ai-assisted
basis: [core-developer]
components: [cpu-68080]
applies_to:
  core: "Core 12900+"
  os: [any]
tags: [68080, tables, lookup-table, code-size, ammx, red-flag, gunnar]
related:
  - core/cpu-68080/coding-guidelines.md
  - core/best-practices/fewer-and-shorter-instructions.md
  - core/best-practices/memory-access-patterns.md
  - core/best-practices/use-all-32-registers.md
  - core/cpu-68080/caches-and-memory.md
sources:
  - "Gunnar (core developer), addition to the coding guidelines: Second addition: minimal instructions, no tables, relayed by WDrijver, 2026-12-26 (sources/official/coding-guidelines/additions.txt)"
---

## Goal

Smaller and faster code on the 128-bit core. Gunnar's rule (G, 2026-12-26):
code written for the new design, 128-bit AMMX included, gets smaller and
faster and uses no new tables.

## Technique

Gunnar's text is in
[coding-guidelines.md](../cpu-68080/coding-guidelines.md), under "Additions
relayed by WDrijver". It leads over every other page here, including the
older table advice in
[memory-access-patterns.md](memory-access-patterns.md).

1. **As few instructions as possible.** Don't stop at the first version
   that works: rework it until the code is minimal and clean (G).
   [fewer-and-shorter-instructions.md](fewer-and-shorter-instructions.md)
   has the rules for each instruction.
2. **No tables in memory.** Compute the result with instructions: a
   multiply with MUL, a divide with DIV, and data in bulk with 128-bit
   AMMX. Don't replace an instruction by a lookup table, the way 8-bit
   machines did MUL and DIV (G).
3. **Raise the red flag.** When a routine seems to need a table, or when
   the instruction-only version comes out longer, don't add the table
   quietly. Stop and report it as a red flag, with the routine, the table
   you would need and why, so the core developer can look at it (G).

What counts as a table here: data in memory that stands in for a
computation, such as a multiply, divide, square, sine or bit-reversal
table. Data that the program works on (pixels, samples, a palette, a
file) is not a table in this sense.

## Evidence

| Variant | Measurement | Core | Test setup |
|---|---|---|---|
| Instructions only against a table in memory | Instructions only is the rule; a table is a red flag | Core 12900+ | Statement (G, 2026-12-26) |

No measurement in the knowledge base yet.

## When not to use

No exception is known. A case that seems to need a table is not an
exception: it is the red flag of step 3.
