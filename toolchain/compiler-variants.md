---
title: ApolloCrossDev compiler variants and patches
type: reference
owner: WDrijver
status: reviewed
origin: ai-assisted
components: [toolchain, cpu-68080]
applies_to:
  core: "any"
  os: [any]
tags: [apollocrossdev, gcc, patches]
related:
  - toolchain/index.md
  - toolchain/c-compiler-options.md
sources:
  - "github.com/WDrijver/ApolloCrossDev README.md"
  - "github.com/WDrijver/ApolloCrossDev GCC-6.50-Base-Linux.sh, GCC-6.50-Stable-Linux.sh, GCC-6.50-Dev-Linux.sh, GCC-13.3.sh, GCC-15.2.sh"
  - "WDrijver (ApolloCrossDev maintainer), 2026-11-02"
  - "github.com/WDrijver/ApolloCrossDev pull requests #5 to #10, #12 and #13 (merged on 2026-11-03)"
  - "github.com/WDrijver/ApolloCrossDev pull request #15 (removes double-indirect-fix.patch) and issue #14"
  - "WDrijver (ApolloCrossDev maintainer), 2026-11-04"
  - "WDrijver (maintainer), 2026-11-11: LineA instructions are not yet implemented; only a few unreleased test cores had them"
  - "github.com/WDrijver/ApolloCrossDev pull requests #26, #28, #29, #30, #34, #35 and #37 (merged 2026-11-16 to 2026-11-25), install scripts at commit c1fba26a4"
  - "github.com/WDrijver/ApolloCrossDev pull requests #47, #50, #52 and #53 (merged 2026-12-29) and Docs/new-fpu-and-128bit-plan.md"
  - "github.com/WDrijver/ApolloCrossDev pull requests #60 to #76 (merged 2026-12-30 and 2026-12-31), GCC-6.50-Dev-Linux.sh at commit e19be81f"
  - "WDrijver, GCC-6.50-Dev install of 2026-11-25: the -Os long long sign test (toolchain/pitfalls/gcc-ifconv-long-long-sign-test.md), 2026-12-06"
---

## Summary

ApolloCrossDev has one install script per compiler variant. All GCC 6.5
variants build the `amiga-gcc-stable` branch of github.com/WDrijver/amiga-gcc
and differ mainly in which Apollo 68080 patches they apply. Use GCC-6.50-Dev.

## Details

### GCC 6.5 variants

| Variant | Script | Apollo patches applied | Use |
|---|---|---|---|
| GCC-6.50-Dev | `GCC-6.50-Dev-Linux.sh`, `-MacOS.sh` | 66 for GCC (see below) | Default, latest |
| GCC-6.50-Stable | `GCC-6.50-Stable-Linux.sh`, `-MacOS.sh` | 7 | Fallback if GCC-6.50-Dev gives problems |
| GCC-6.50-Base | `GCC-6.50-Base-Linux.sh`, `-MacOS.sh` | none | Original baseline (November 2024) |

Each variant installs into its own folder `Compilers/<variant>`, so several
can be installed side by side. All three set `MUIMASTER_VMIN` to 19 in
`mui.h`, so MUI programs also open on MUI 3.8 (from 2026-11-03).

GCC patches applied by GCC-6.50-Dev (install scripts at ApolloCrossDev commit
`e19be81f`, 2026-12-31), from `Compilers/_archives/patches/`. The first
twelve date from ApolloCrossDev pull request #15 (2026-11-04):

| Patch | Author |
|---|---|
| `q4d-candidate.patch` | Ioannis Kouretsidis (JohnStuggi) |
| `q7k-post-q4d-candidate.patch` | Ioannis Kouretsidis (JohnStuggi) |
| `opt-absolute-volatile-fix.patch` | Morten |
| `opt-pipeline-cc0-fix.patch` | Morten |
| `opt-shift-lsr-signext-fix.patch` | Morten |
| `postinc-size-fix.patch` | Morten |
| `bbb-autoinc-direct-add-fix.patch` | TuKo1982 |
| `opt-shift-jump-fix.patch` | TuKo1982 |
| `opt-elim-shift-count-fix.patch` | TuKo1982 |
| `m68k-mrtd-call-pop.patch` | TuKo1982 |
| `m68k-sincos-constraint-fix.patch` | TuKo1982 |
| `m68k-dbra-hi-addrreg-fix.patch` | TuKo1982 |
| `m68k-btst-mem-offset-fix.patch` (PR #26, 2026-11-16) | WDrijver |
| `reload-ind-equiv-offset-fix.patch` (PR #28, 2026-11-17) | WDrijver |
| `bbb-autoinc-converted-insn-fix.patch` (PR #29, 2026-11-24) | delwall |
| `bbb-invalidate-mem-fix.patch` (PR #30, 2026-11-24) | delwall |
| `bbb-autoinc-fixup-constraints-fix.patch` (PR #34, 2026-11-24) | WDrijver |
| `bbb-propagate-moves-bb-boundary-fix.patch` (PR #35, 2026-11-25) | WDrijver |
| `bbb-propagate-moves-addr-exit-fix.patch` (PR #37, 2026-11-25) | WDrijver |
| `bbb-strcpy-skipped-reader-fix.patch` (2026-12-09) | WDrijver |
| `m68k-peephole2-overlap-copy-fix.patch` (2026-12-05) | WDrijver |
| `m68k-setmem-fill-word-fix.patch` (2026-12-10) | WDrijver |
| `bbb-eh-handler-live-fix.patch` (PR #52, 2026-12-29) | WDrijver |
| `libgcc-unwind-fpu-regs-fix.patch` (PR #52, 2026-12-29) | WDrijver |
| `dwarf2out-eh-frame-align-fix.patch` (PR #52, 2026-12-29) | WDrijver |
| `m68k-new-fpu.patch` (PR #47, 2026-12-29) | WDrijver |
| `m68k-move3q.patch` (PR #51, 2026-12-29): the option `-mmove3q`, off by default | WDrijver |

Added by pull requests #60 to #76 (2026-12-30 and 2026-12-31), all by WDrijver:

| Patches | What for |
|---|---|
| `m68k-68080-fpu-latency`, `-pipeline`, `-dbra-counter`, `-fpu-unroll` | Order of instructions for the 68080 pipeline; loop counter of `dbra` in Dn |
| `m68k-bbb-wide-reg-masks`, `m68k-new-fpu-32-regs`, `m68k-new-data-regs` | FP8-FP31 and D8-D31, off by default |
| `m68k-private-regparm`, `m68k-68080-moviw`, `m68k-68080-move16` | Register parameters for private functions, `moviw.l`, `move16` and `clr16`, on by default |
| 17 patches `bbb-*-fix.patch` of pull requests #60 to #74 | Wrong code in the bbb pass |
| `reload-nested-input-fix`, `reload-postinc-inherit-fix`, `reload-call-argument-fix`, `dse-constant-address-fix`, `alias-register-arguments-fix`, `m68k-new-fpu-reload-address-fix`, `libgcc-unwind-return-address-fix` | Wrong code in GCC itself |
| `haifa-max-issue-fpu-fix` | Compiler crash on large float functions |
| `m68k-arg-reg-number-fix`, `bbb-operand-checks-fix`, `sched-epilogue-note-fix` (PR #76) | GCC used memory of other objects: compiler crash on x86-64 Linux |

The new FPU also has patches for binutils, newlib, libnix and clib2
(`*-new-fpu.patch`); see
[c-compiler-options.md](c-compiler-options.md#the-fpu-instructions).

Until pull request #15 GCC-6.50-Dev also applied `double-indirect-fix.patch` by Marcel
(r3dbug). It stopped GCC from generating memory indirect addressing, and
made GCC crash on computed gotos through a table (`jmp ([table,dN.l*4])`,
for example in Lua's `lvm.c`). It was removed because the 68080 has full
double indirect addressing (WDrijver, 2026-11-04).

GCC-6.50-Stable applies `q2g-stable.patch`, the four patches by Morten,
`m68k-btst-mem-offset-fix.patch` and `reload-ind-equiv-offset-fix.patch`.
It applies none by TuKo1982 and none of the bbb fixes.

### Known GCC bugs and which variant fixes them

| Bug | Pitfall | Dev | Stable | Base |
|---|---|---|---|---|
| bbb pass counts a post-increment twice | [gcc-bbb-autoinc.md](pitfalls/gcc-bbb-autoinc.md) | Fixed | Not fixed | Not fixed |
| bbb pass deletes needed instructions around shifts | [gcc-bbb-shift-wrong-code.md](pitfalls/gcc-bbb-shift-wrong-code.md) | Fixed | Not fixed | Not fixed |
| ICE with `-mrtd` | [gcc-mrtd-calling-convention.md](pitfalls/gcc-mrtd-calling-convention.md) | Fixed | Not fixed | Not fixed |
| ICE on `sinf`/`cosf` with `-ffast-math` | [gcc-fsincos-ice.md](pitfalls/gcc-fsincos-ice.md) | Fixed | Not fixed | Not fixed |
| 16-bit loop counter in an address register runs away | [gcc-dbra-address-register-loop.md](pitfalls/gcc-dbra-address-register-loop.md) | Fixed | Not fixed | Not fixed |
| `btst` tests the wrong byte of a bit field in memory | [gcc-btst-memory-bit-number.md](pitfalls/gcc-btst-memory-bit-number.md) | Fixed | Fixed | Not fixed |
| bbb pass fixes up a post-increment it just made; pointer stride too small | [gcc-bbb-autoinc-converted-insn.md](pitfalls/gcc-bbb-autoinc-converted-insn.md) | Fixed | Not fixed | Not fixed |
| bbb pass keeps a stale memory value after a store; wrong 64-bit results | [gcc-bbb-stale-memory-value.md](pitfalls/gcc-bbb-stale-memory-value.md) | Fixed | Not fixed | Not fixed |
| ICE "insn does not satisfy its constraints" after an auto-increment | [gcc-bbb-autoinc-fixup-ice.md](pitfalls/gcc-bbb-autoinc-fixup-ice.md) | Fixed | Not fixed | Not fixed |
| ICE in `schedule_region` when bbb moves a copy out of a loop | [gcc-bbb-propagate-moves-ice.md](pitfalls/gcc-bbb-propagate-moves-ice.md) | Fixed | Not fixed | Not fixed |
| bbb pass gives an early loop exit the old pointer value | [gcc-bbb-propagate-moves-loop-exit.md](pitfalls/gcc-bbb-propagate-moves-loop-exit.md) | Fixed | Not fixed | Not fixed |
| ICE in `print_operand_address2` on computed gotos (Dev builds of 2026-11-03 only) | [double-memory-indirect.md](../core/pitfalls/double-memory-indirect.md) | Fixed (patch removed) | Not affected | Not affected |
| At `-Os`, if-conversion and bbb test a `long long` against 0 by its high half | [gcc-ifconv-long-long-sign-test.md](pitfalls/gcc-ifconv-long-long-sign-test.md) | **Not fixed** (2026-12-06) | Not checked | Not checked |
| bbb pass s drops a load whose register is still read; stale pointer | [gcc-bbb-strcpy-skipped-reader.md](pitfalls/gcc-bbb-strcpy-skipped-reader.md) | Fixed (2026-12-09) | Not checked | Not checked |
| peephole2 merges two overlapping byte copies into one word copy | [gcc-peephole2-overlapping-copy.md](pitfalls/gcc-peephole2-overlapping-copy.md) | Fixed (2026-12-09) | Not checked | Not checked |
| Wrong code for bit fields, 8 and 16-bit values, stored pointers, FP registers saved in a frame, and register arguments; also in integer code | Pull requests #64, #65, #67 to #70 and #73, each patch header has the case | Fixed (2026-12-31) | Not checked | Not checked |
| Compiler crash on x86-64 Linux: segmentation fault or ICE in `m68k_output_movem`, for example in clib2 during the install | Pull request #76 | Fixed (2026-12-31) | Not checked | Not checked |
| C++ exceptions: crash, abort or wrong `double` after a `catch` | [gcc-cpp-exceptions-wrong-values.md](pitfalls/gcc-cpp-exceptions-wrong-values.md) | Fixed (2026-12-29) | Not checked | Not checked |

"Fixed" means the install script applies the patch at ApolloCrossDev commit
`e19be81f` (2026-12-31). "Not fixed" means the bug was reproduced with an
install of the date given and that no patch for it was added since; the bbb
pass is not free of bugs in GCC-6.50-Dev. A fix only reaches you when you reinstall the
variant; an older install still has the bug. Each pitfall gives the date from
which an install has the fix.

`m68k-amigaos-gcc --version` prints `6.5.0b 240104120137` for every install,
so it does not tell which patches you have. Check the date of the install
(`ls -l <prefix>/libexec/gcc/m68k-amigaos/6.5.0b/cc1`) against the merge dates
above. When a bbb bug is suspected, compile the file again with `-fbbb=-`: if
the problem goes away, it is in the bbb pass.

### 68080 instructions the compiler generates

The ApolloCrossDev README lists `cmpiw.l`, `addiw.l`, `dbra.l` and
`moviw.l`, among others. The GCC source with the patches has output patterns for all of them (SRC):

| Instruction | GCC emits it for | Where |
|---|---|---|
| `cmpiw.l` | comparing a long with a 16-bit immediate | `m68k.md` |
| `addiw.l` | adding a 16-bit immediate to a long | `m68k.c` |
| `dbra.l` (`dbral`) | a loop with a 32-bit counter | `m68k.md` |
| `moviw.l` | a constant from -32768 to 32767 that `moveq` can't hold | `m68k-68080-moviw.patch` |
| `move16`, `clr16` | copying or clearing a block of a known size | `m68k-68080-move16.patch` |

`moviw.l` needs an install from 2026-12-30 or later, `move16` and `clr16` one from
2026-12-31. CI checks this (for the blocks, see
[c-compiler-options.md](c-compiler-options.md#options-for-the-68080-integer-unit)):

```c
// kb:compile
// kb:expect cmpiw.l #1000,
// kb:expect addiw.l #1000,
// kb:expect dbral
// kb:expect moviw.l #1000,d0
int is_k(long x) { return x == 1000; }
void add_k(long *p) { *p += 1000; }
long k(void) { return 1000; }
long sum(const long *p, long n)
{
    long s = 0, i;
    for (i = 0; i < n; i++)
        s += p[i];
    return s;
}
```

With an FPU option it also writes the new FPU instructions, see
[c-compiler-options.md](c-compiler-options.md#the-fpu-instructions).

On the ApolloCrossDev roadmap: `move2.b`. Not planned: `clr.q`,
`movs.b/w` and `movz.b/w`. MOVE3Q has an option, `-mmove3q`. It is off by
default; leave it off.

`mov3q`, `clr.q`, `movs` and `movz` were LineA instructions in older texts.
The decoder sheet has no LineA instructions. MOVS and MOVZ exist with another encoding
([core/cpu-68080/prm/index.md](../core/cpu-68080/prm/index.md)), which GCC does
not generate. The fused pairs (`moveq #0` + `move.b`, `move.w` + `ext.l`) give the
same effect.

### GCC 13 and 15 (beta)

Scripts `GCC-13.1.sh`, `GCC-13.2.sh`, `GCC-13.3.sh` and `GCC-15.2.sh` build
the branches `amiga-gcc-13.x` and `amiga-gcc-15.2`. They are beta and their
scripts apply none of the Apollo patches above, and they do not support
`-m68080`.

## Differences from AmigaOS / AROS / 68060

- The Apollo patches exist only for GCC 6.5. A newer GCC is not automatically
  better for Apollo V4: it lacks these patches.

## Do / Don't

- DO use GCC-6.50-Dev for Apollo V4 code.
- DO try GCC-6.50-Stable when you suspect a compiler bug in GCC-6.50-Dev, and
  report the difference.
- DON'T use the GCC 13 or 15 beta for Apollo V4 code. They cannot target the
  68080.
