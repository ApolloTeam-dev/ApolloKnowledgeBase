---
title: vasm -m68080 turns absolute destinations into PC-relative ones
type: pitfall
owner: TuKo1982
status: reviewed
origin: ai-assisted
basis: [official, source-code]
components: [toolchain, cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [vasm, pc-relative, optimization, memory-corruption, 68080]
related:
  - core/pitfalls/pc-relative-destination.md
  - toolchain/vasm-assembler.md
sources:
  - "TuKo1982, 68080 compilation and optimisation guide (2026-10-30), sections 0 (rule 22) and 9.4"
  - "ApolloCrossDev Compilers/_archives/vasm/vasm.tar.tar: vasm 2.0f"
---

## Symptom

Silent memory corruption in assembly code that writes to a label: the write
lands at the wrong address. The source looks correct, because the label is
written as an absolute address.

## Cause

- With `-m68080`, vasm optimizes an absolute destination `move.x <src>,label`
  into a PC-relative destination `label(pc)` by default.
- According to the manual, the 68080 computes a PC-relative destination wrongly
  when the source uses the full extension format (for example `(table.l,d0.w)` or memory
  indirect). See [core/pitfalls/pc-relative-destination.md](../../core/pitfalls/pc-relative-destination.md).
- That core behaviour is **not confirmed for Core 13012**: it comes from the
  manual only. The rewrite by vasm is certain, and the form under "Right" is
  safe either way.
- ApolloCrossDev ships vasm 2.0f (SRC). The vasm author has been informed; a fix will come in a future ApolloCrossDev
  update.

## Wrong

```asm
    move.b  (table.l,d0.w),result   ; vasm -m68080 emits result(pc)
```

## Right

Address the destination through a register in code that combines a
full-format source with a label destination:

```asm
    lea     result,a1
    move.b  (table.l,d0.w),(a1)
```

## Detection

Assemble with a listing (`-L file.lst`) and look for MOVE and other
instructions above with destination mode 7/2 (`d16(pc)`) and a full-format
source operand.

## Evidence

| Claim | Source | Core | Method |
|---|---|---|---|
| PC-relative destination is not calculated correctly with some extended source formats | (official) PRM, integer unit page | any | Manual |
| The fix belongs in vasm `cpu.c`: `APOLLO_PCDEST` misses operand types DN/MA/MI/BS/CT | (SRC) | any | vasm source |
| ApolloCrossDev ships vasm 2.0f | (SRC) | any | `vasm.c`: `_VER "vasm 2.0f"` |
