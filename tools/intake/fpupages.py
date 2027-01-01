"""The FPU pages of core/cpu-68080/prm/ (fpu-unit.md and fpu/), used by
prm68080.py.

The manual (AC68080PRM.odt) describes the old FPU instructions, BANK on FPU
instructions and an unfinished form of the new encoding. The core developer's
rule is: always the new FPU encoding, never FMOVEM, no BANK (2026-12-26). So
these pages are built from three sources, in this order of rank:

1. encodings, names and availability: the core developer's decoder sheet, read
   from core/cpu-68080/decoder/3dnow.md (cpudecoder.py makes that file, so run
   it first). An opcode is never typed here;
2. what an instruction does: the core developer's answers, and the hardware
   tests tools/v4/tests/fpu-new-encoding and fpu-new-forms;
3. the manual, for descriptions that the first two confirm.

As in ammxpages.py, an instruction that a new sheet drops or marks planned
disappears, and one that no page describes stops the converter."""
import os
import re

from ammxpages import CORE, LABEL, OUT, ROOT, SHEET_ODS, tidy
from covered_core import TESTED

SHEET = "core/cpu-68080/decoder/3dnow.md"
TESTS = "`tools/v4/tests/fpu-new-encoding` and `fpu-new-forms`"
# The core the tests last passed on.
MEASURED = TESTED["fpu"]
SIZES = {"l": 0x00, "s": 0x20, "d": 0x40, "r": 0xE0}

SOURCES = [
    f"Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods ({SHEET})",
    "Gunnar (core developer), answers on register numbers, Fload and FstoreM, "
    "2026-12-18 and 2026-12-25 (relayed by WDrijver)",
    "Gunnar (core developer), addition to the coding guidelines: Coding style, "
    "relayed by WDrijver, 2026-12-26 "
    "(sources/official/coding-guidelines/additions.txt)",
    "Hardware tests tools/v4/tests/fpu-new-encoding and "
    "tools/v4/tests/fpu-new-forms on a V4 UniCorn",
    "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (FPU pages)",
]


def sheet_rows():
    """{NAME: (name, word 1, word 2)} of the instructions the core has."""
    rows = {}
    with open(os.path.join(ROOT, SHEET), encoding="utf-8") as f:
        for ln in f:
            m = re.match(r"^\| ([^|]+) \| `(1111 110[^`]+)` \| `([^`]+)` \| (\w+) \|", ln)
            if m and m.group(4) in ("yes", "drawbacks"):
                rows[m.group(1).split()[0].upper()] = m.groups()[:3]
    return rows


ROWS = sheet_rows()


def opcode(key):
    return int(ROWS[key][2].split()[-1], 2)


def dcw(key, text, ea, size, hi, lo=0):
    """One example line. ea: the EA field, or an FP register for size r (32 +
    a data register D16-D31 is not used in examples). hi and lo: the registers
    (or Count) of word 2 bits 15-12 and 11-8; a constant field of the sheet
    replaces hi."""
    f = ROWS[key][2].split()
    if re.fullmatch("[01]{4}", f[0]):
        hi = int(f[0], 2)
    a = ea >> 4 if size == "r" else 0
    e = ea & 15 if size == "r" else ea
    w1 = 0xFC00 | a << 8 | (hi >> 4) << 7 | (lo >> 4) << 6 | e
    w2 = (hi & 15) << 12 | (lo & 15) << 8 | SIZES[size] | opcode(key)
    return f"    dc.w    ${w1:04X},${w2:04X}      ; {text}"


class Page:
    """table: rows (key, operands, operation). asm: arguments of dcw(). body:
    lines after the example. dos: the DO / DON'T rules."""

    def __init__(self, slug, title, summary, table, asm, body, dos, tags=()):
        self.slug, self.title, self.summary = slug, title, summary
        self.table = [r for r in table if r[0] in ROWS]
        self.asm = [r for r in asm if r[0] in ROWS]
        self.body, self.dos, self.tags = body, dos, list(tags)
        self.keys = [r[0] for r in table]


A2, A2P, A2M = 0x12, 0x1A, 0x22

PAGES = [
    Page("fload", "Fload, Fstore: load and store a floating point register",
         "Moves one value between memory or a data register and FP0-FP31, and "
         "converts it.",
         [("FLOAD", "`(ea),FPd`", "FPd = the long, single or double at (ea)"),
          ("FSTORE", "`FPb,(ea)`", "(ea) = FPb as a long, single or double")],
         [("FLOAD", "fload.d (a2)+,fp18", A2P, "d", 18),
          ("FLOAD", "fload.l d0,fp4", 0, "l", 4),
          ("FSTORE", "fstore.d fp20,(a2)", A2, "d", 20),
          ("FSTORE", "fstore.l fp18,d1", 1, "l", 18)],
         ["- The FP register is in word 2 bits 15-12, with its 5th bit in B, for "
          "both instructions (G, 2026-12-25).",
          "- A double keeps all 64 bits, both ways.",
          "- **Fstore.L and Fstore.S round as FPCR says** (M): bits 5-4 are 00 for "
          "nearest (a tie goes to even), 01 to zero, 10 down, 11 up. The old FMOVE.L "
          "and FMOVE.S to memory do the same.",
          "- With 00 in FPCR, Fstore.L of 2.75 gives 3, and -2.75 gives -3. A value "
          "that does not fit gives the nearest limit: 3000000000 gives $7FFFFFFF.",
          "- **Fstore with R = 1 cuts off the fraction** (M, with FPCR on nearest), to "
          "memory and to Dn: FF = 00 stores a signed long, FF = 11 an unsigned long. "
          "`$FC01 $1082` stores FP1 to D1 as a signed long, `$FC01 $10E2` as an "
          "unsigned long.",
          "- Signed: 2.75 gives 2, -2.75 gives -2, too large gives $7FFFFFFF. "
          "Unsigned: 3000000000 gives $B2D05E00, too large gives $FFFFFFFF, and a "
          "negative value gives the signed result: -2.75 gives $FFFFFFFE, not 0.",
          "- In the other FPU instructions, R = 1 with FF = 11 means a register as the "
          "first operand. In Fstore it is the unsigned store: `$FC01 $10E2` writes D1, "
          "not FP1. Copy FP to FP with Fload."],
         ["- DO use Fstore with R = 1 (round to zero) to convert a float to an integer "
          "as C does. FINTRZ and then Fstore.L gives the same signed result.",
          "- DON'T use Fstore with R = 0 and FF = 11: the sheet doesn't have it, and "
          "the core writes 16 bits that differ from run to run.",
          "- DON'T use the old FMOVE, FMOVERZ or FMOVEURZ in new code (G, "
          "2026-12-26)."],
         ["fmove", "convert", "rounding", "fmoverz"]),
    Page("floadm", "FloadM, FstoreM: load and store several FP registers",
         "Moves 1 to 32 consecutive FP registers from or to memory.",
         [("FLOADM", "`(ea),FPn-FPm`", "Count + 1 registers from the first one on = "
           "memory"),
          ("FSTOREM", "`FPn-FPm,(ea)`", "memory = Count + 1 registers from the first "
           "one on")],
         [("FSTOREM", "fstorem.d fp18-fp20,(a2)+", A2P, "d", 18, 2),
          ("FLOADM", "floadm.d (a2)+,fp1-fp3", A2P, "d", 1, 2),
          ("FSTOREM", "fstorem.d fp0-fp31,(a2)+", A2P, "d", 0, 31),
          ("FLOADM", "floadm.d (a2)+,fp0-fp31", A2P, "d", 0, 31)],
         ["- The first register is in word 2 bits 15-12, with its 5th bit in B. "
          "Count is in bits 11-8, with its 5th bit in D.",
          "- **Count is the number of registers minus 1.**",
          "- In size .D each register takes 8 bytes, the lowest register at the "
          "lowest address. (An)+ moves the pointer by 8 x (Count + 1).",
          "- The size field makes no difference on this core: .L and .S also store "
          "8 bytes per register. Write .D.",
          "- -(An) works: the registers stay in ascending order in memory."],
         ["- DO save FP0-FP31 with one FstoreM.D and restore them with one FloadM.D "
          "(G, 2026-12-26). That takes 256 bytes and keeps all 64 bits.",
          "- DON'T use FMOVEM: \"Never use FMOVEM again\" (G, 2026-12-26).",
          "- DON'T put the number of registers in Count: subtract 1."],
         ["fmovem", "save", "restore", "context-switch"]),
    Page("fadd", "FADD, FSUB: floating point add and subtract",
         "Adds the first operand to FPb, or subtracts it from FPb, and writes the "
         "result to FPd.",
         [("FADD", "`(ea),FPb,FPd`", "FPd = FPb + (ea)"),
          ("FSUB", "`(ea),FPb,FPd`", "FPd = FPb - (ea)")],
         [("FADD", "fadd fp1,fp18,fp20", 1, "r", 18, 20),
          ("FADD", "fadd.d (a2)+,fp4,fp4", A2P, "d", 4, 4),
          ("FSUB", "fsub.l d0,fp18,fp20", 0, "l", 18, 20)],
         ["With fp1 = 9 and fp18 = 16, FADD gives 25 and FSUB gives 7.", "",
          "The result is a double, but its last bit can differ from C on another "
          "computer: 0.1 + 0.2 gives $3FD3333333333333, where IEEE rounding gives "
          "$3FD3333333333334."],
         ["- DON'T swap the operands of FSUB: the first one is what gets "
          "subtracted."],
         ["float"]),
    Page("fmul", "FMUL, FDIV: floating point multiply and divide",
         "Multiplies FPb by the first operand, or divides FPb by it, and writes the "
         "result to FPd.",
         [("FMUL", "`(ea),FPb,FPd`", "FPd = FPb x (ea)"),
          ("FDIV", "`(ea),FPb,FPd`", "FPd = FPb / (ea)")],
         [("FMUL", "fmul fp1,fp18,fp20", 1, "r", 18, 20),
          ("FMUL", "fmul.s (a2),fp18,fp20", A2, "s", 18, 20),
          ("FDIV", "fdiv fp1,fp18,fp20", 1, "r", 18, 20)],
         ["With fp1 = 2 and fp18 = 9, FMUL gives 18 and FDIV gives 4.5.", "",
          "- FMUL is as precise as a double: 0.1 x 0.1 and (1 + 2^-26)^2 were exact "
          "to the last bit.",
          "- **FDIV gives about 40 bits of fraction, not 52**: 1 / 3 gives "
          "$3FD5555555555000. That is a design choice (G, 2026-10-30), see "
          "[fpu-precision-and-rounding.md]"
          "(../../../pitfalls/fpu-precision-and-rounding.md).",
          "- 9 / 0 gives infinity."],
         ["- DON'T swap the operands of FDIV: the first one is the divisor.",
          "- DO multiply by a constant 1/x instead of dividing by a constant x: it is "
          "faster and more precise here."],
         ["float", "precision"]),
    Page("fsqrt", "FSQRT: floating point square root",
         "Writes the square root of the first operand to FPd.",
         [("FSQRT", "`(ea),FPd`", "FPd = square root of (ea)")],
         [("FSQRT", "fsqrt fp1,fp20", 1, "r", 0, 20),
          ("FSQRT", "fsqrt.d (a2),fp20", A2, "d", 0, 20)],
         ["With fp1 = 16 the result is 4.", "",
          "**The result has about 33 correct bits**, not the 53 of a double: the "
          "square roots of 3 and 0.1 were off by 2^-33. When you need more, add a "
          "Newton step; see [fpu-precision-and-rounding.md]"
          "(../../../pitfalls/fpu-precision-and-rounding.md).", "",
          "A negative operand gives a NaN with an unusual bit pattern "
          "($7FF0000000100000)."],
         ["- DO put instructions that don't need the result behind it.",
          "- DON'T use it where a result must match C on another computer."],
         ["float", "precision"]),
    Page("fneg", "FNEG, FABS: negate and absolute value",
         "Writes the first operand with the opposite sign, or without its sign, to "
         "FPd.",
         [("FNEG", "`(ea),FPd`", "FPd = -(ea)"),
          ("FABS", "`(ea),FPd`", "FPd = (ea) without its sign")],
         [("FNEG", "fneg fp1,fp20", 1, "r", 0, 20),
          ("FABS", "fabs fp1,fp20", 1, "r", 0, 20),
          ("FABS", "fabs.s (a2),fp20", A2, "s", 0, 20)],
         ["With fp1 = 9, FNEG gives -9. With fp1 = -2.5, FABS gives 2.5."],
         ["- DO use the (ea) form to load and change the sign in one instruction."],
         ["float"]),
    Page("fint", "FINT, FINTRZ: round to an integer",
         "Rounds the first operand to a whole number and writes it to FPd as a "
         "float.",
         [("FINT", "`(ea),FPd`", "FPd = (ea) rounded to the nearest whole number"),
          ("FINTRZ", "`(ea),FPd`", "FPd = (ea) without its fraction (rounded to zero)")],
         [("FINT", "fint fp1,fp20", 1, "r", 0, 20),
          ("FINTRZ", "fintrz fp1,fp20", 1, "r", 0, 20),
          ("FINTRZ", "fintrz.d (a2),fp20", A2, "d", 0, 20)],
         ["With fp1 = -2.75, FINT gives -3 and FINTRZ gives -2.", "",
          "The sheet calls the destination \"FB\" here, but its bits 11-8 are the "
          "destination, as in FNEG and FABS."],
         ["- DO use FINTRZ for a C cast to an integer, then Fstore.L "
          "([fload.md](fload.md))."],
         ["float", "rounding"]),
    Page("fcmp", "FCMP, FTST: compare and test",
         "Set the FP condition codes from a comparison or from one value.",
         [("FCMP", "`(ea),FPb`", "flags of FPb - (ea)"),
          ("FTST", "`(ea)`", "flags of (ea)")],
         [("FCMP", "fcmp fp1,fp18", 1, "r", 0, 18),
          ("FCMP", "fcmp.d (a2),fp18", A2, "d", 0, 18),
          ("FTST", "ftst fp1", 1, "r", 0, 0)],
         ["- FPb of FCMP is in word 2 bits 11-8, with its 5th bit in D.",
          "- **Infinity compared with the same Infinity gives \"unordered\", not "
          "\"equal\"** (measured, 2026-12-31).",
          "- The flags are the ones that FBcc tests. With fp1 = 9 and fp18 = 16, "
          "FBGT after `fcmp fp1,fp18` branches."],
         ["- DO read `fcmp a,b` followed by FBGT as \"branch when b > a\", as with "
          "CMP and Bcc."],
         ["float", "condition-codes", "fbcc"]),
]


UNIT_MD = """\
- 32 registers, FP0-FP31, of 64 bits each: the double format of C, with 11 bits
  exponent and 52 bits fraction. There is no 80-bit extended format as on the
  6888x.
- FP0-FP31 are a register file of their own. They are not D0-D31 (G,
  2026-12-25).
- An instruction has up to three operands: a source from memory, a data register
  or an FP register, a second FP register, and a destination.
- The unit is fully pipelined: it takes a new instruction every cycle. When a
  result is not ready yet, an instruction that needs it waits; you don't have to
  keep track. An add or multiply takes about 6 cycles
  ([fpu-performance-model.md](../fpu-performance-model.md)).

### Which instructions to use

**Always use the new FPU encoding**, line-F id 6, and never BANK on it (G,
2026-12-26). The format and the list of all instructions are in
[fpu/fpu-format.md](fpu/fpu-format.md).

The old FPU instructions, line-F id 1, reach FP0-FP7 only. The core still has
them for existing programs ([decoder/fpu.md](../decoder/fpu.md)). New code needs
them in these cases only, because the new encoding has no form for it:

| Need | Old instruction |
|---|---|
| Branch on an FP condition | FBcc, FScc, [FDBcc](fpu/fdbcc-l.md) after FCMP or FTST |
| Control registers (FPCR, FPSR, FPIAR) | FMOVE to or from them |
| Sine, logarithm and the like | the microcode functions below |

### Microcode functions

```text
facos fasin fatan fatanh fcos fcosh fetox fetoxm1 fgetexp fgetman flog10 flog2
flogn flognp1 fmod frem fscale fsin fsincos fsinh ftan ftanh ftentox ftwotox
```

- They are slow, and the sheet marks them "available, with drawbacks".
- Their results have 31 to 40 correct bits (sine, cosine, tangent, arc tangent,
  exponent and logarithm of 0.5).
- They leave FP4-FP31 and D8-D31 alone. (The manual says that they overwrite E23,
  which is D31; a test of ten functions showed no change.)
- Packed decimal is not implemented, as on the 68040 and 68060."""


FORMAT_MD = """\
The FPU instructions for new code are line-F, coprocessor id 6. They reach all
32 registers FP0-FP31 without BANK.

### Encoding

| Word | Bits | Content |
|---|---|---|
| 1 | 15-9 | `1111110` |
| 1 | 8 | A: bit 4 of an FP register in the EA field |
| 1 | 7 | B: bit 4 of the register in word 2 bits 15-12 |
| 1 | 6 | D: bit 4 of the register in word 2 bits 11-8 |
| 1 | 5-3 | EA mode |
| 1 | 2-0 | EA register |
| 2 | 15-12 | FPb, or a constant that selects the instruction; the only register of Fload, Fstore, FloadM and FstoreM |
| 2 | 11-8 | FPd, or Count |
| 2 | 7 | R |
| 2 | 6-5 | FF |
| 2 | 4 | `0` |
| 2 | 3-0 | opcode |

A register number is its 5th bit x 16 + the 4-bit field. The 5th bit goes with
the position of the field, whatever the sheet calls the field (G, 2026-12-25).

### The first operand

| R | FF | First operand |
|---|---|---|
| 0 | 00 | signed long (.L) |
| 0 | 01 | single (.S) |
| 0 | 10 | double (.D), memory only |
| 1 | 11 | FP register: its number is A and the 4 low bits of the EA field |

With R = 0 the EA field is:

| Operand | Mode | Register | A |
|---|---|---|---|
| D0-D7 | 000 | 0-7 | 0 |
| (An) | 010 | An | 0 |
| (An)+ | 011 | An | 0 |
| -(An) | 100 | An | 0 |
| d16(An) | 101 | An | 0 |
| d8(An,Xn) | 110 | An | 0 |
| abs.W, abs.L | 111 | 0, 1 | 0 |
| d16(PC), d8(PC,Xn) | 111 | 2, 3 | 0 |
| #imm | 111 | 4 | 0 |

- (An)+ and -(An) move the pointer by the size of the operand: 4 or 8 bytes.
- An immediate is 2 words (.L, .S) or 4 words (.D) after word 2.
- **Only D0-D7 can be an operand.** Mode 001 reads the address register An, and
  A = 1 makes no difference for a data register: the field that would be D9 or
  D25 reads A1, the one for D17 reads D1. Fstore writes to D1 in the same way.
- Not tested: abs.W and d8(PC,Xn).

### Condition codes

Fload, FADD, FSUB, FMUL, FNEG, FCMP and FTST set the FP condition codes; Fstore
leaves them alone. The manual says that FDIV, FSQRT and FABS set them too. The
old FBcc, FScc and FDBcc test these flags.

### Instructions

"""

FDBCC_MD = """\
`FDBcc.L Dn,<label>`: when the condition is true, go on with the next
instruction. Otherwise subtract 1 from Dn, and branch to the label unless Dn is
now -1.

This is an old FPU instruction (line-F id 1). The new encoding has no form for
it, and the decoder sheet does not list FBcc, FScc and FDBcc.

### Encoding

| Word | Bits | Content |
|---|---|---|
| 1 | 15-3 | `1111001001001` |
| 1 | 2-0 | Dn |
| 2 | 15-6 | `0000000000` |
| 2 | 5-0 | condition |
| 3 | 15-0 | displacement from the address of word 3 |

A displacement is always even. **Bit 0 = 1 selects the 32-bit counter** (.L);
with bit 0 = 0 it is the FDBcc.W of the 68040. No condition codes change.

### Example

```asm
.loop:
    addq.l  #1,d1
    dc.w    $F248,$0000,$FFFB   ; fdbf.l d0,.loop (-6, bit 0 = 1)
```
"""


def frontmatter(title, tags, related):
    out = ["---", f'title: "{title}"', "type: reference", "owner: WDrijver",
           "status: draft", "origin: official",
           "basis: [core-developer, measured, official]",
           f'measured_on: "{MEASURED}"', "components: [cpu-68080]",
           "applies_to:", f"  core: {LABEL}", "  os: [any]",
           f'confirmed_on: "{CORE}"', f"tags: [{', '.join(tags)}]", "related:"]
    out += [f"  - {r}" for r in related]
    out += ["sources:"] + [f'  - "{s}"' for s in SOURCES]
    out += [f"generated_from: {SHEET_ODS}", "---", "",
            "<!-- GENERATED by tools/intake/prm68080.py (fpupages.py) from "
            f"{SHEET_ODS}. Do not edit: change fpupages.py and regenerate. -->", ""]
    return out


def shown(key):
    return ROWS[key][0].split()[0]


def evidence(up):
    return ["### Evidence", "", "| Claim | Source | Method |", "|---|---|---|",
            "| Encoding, name and availability | (G) | Decoder sheet, "
            f"[decoder/3dnow.md]({up}decoder/3dnow.md) |",
            f"| The results above | (M, {MEASURED}) | {TESTS}, V4 UniCorn |", ""]


def render(p):
    out = frontmatter(p.title, ["68080", "fpu"] + sorted(
        {k.lower() for k, *_ in p.table} | set(p.tags)),
        [f"{OUT}/fpu/fpu-format.md", f"{OUT}/fpu-unit.md",
         "core/cpu-68080/decoder-reading-rules.md"])
    out += ["## Summary", "", p.summary, "", "## Details", "",
            "| Instruction | Operands | Result |", "|---|---|---|"]
    out += [f"| {shown(k)} | {o} | {op} |" for k, o, op in p.table]
    out += ["", "The first operand can be a long, single or double; "
            "[fpu-format.md](fpu-format.md) has the operand types, the EA modes and "
            "the condition codes.", "", "### Encoding", "",
            "| Instruction | Word 1 | Word 2 |", "|---|---|---|"]
    out += [f"| {shown(k)} | `{ROWS[k][1]}` | `{ROWS[k][2]}` |" for k, *_ in p.table]
    out += ["", "### Example", "", "ApolloCrossDev's vasm (from 2027-01-01 on) "
            "and its GNU assembler know this encoding. The words:", "", "```asm"]
    out += [dcw(*r) for r in p.asm] + ["```", ""] + p.body + [""]
    out += evidence("../../")
    out += ["## Differences from AmigaOS / AROS / 68060", "",
            "- The 68040, 68060 and 6888x have FPU instructions with 2 operands and "
            "8 registers. They don't have this encoding.",
            "", "## Do / Don't", ""] + p.dos
    return f"fpu/{p.slug}.md", tidy(out)


def listing(prefix=""):
    out = ["| Instruction | Result | Page |", "|---|---|---|"]
    for p in PAGES:
        for k, _, op in p.table:
            out.append(f"| {shown(k)} | {op} | [{p.slug}.md]({prefix}{p.slug}.md) |")
    return out


def files():
    known = {k for p in PAGES for k in p.keys}
    missing = sorted(set(ROWS) - known)
    if missing:
        raise SystemExit("fpupages.py: the decoder sheet has instructions that no "
                         f"page describes: {', '.join(missing)}")
    out = dict(render(p) for p in PAGES if p.table)
    text = frontmatter("FPU: instruction format and overview",
                       ["68080", "fpu", "float", "encoding", "newfpu"],
                       [f"{OUT}/fpu-unit.md", "core/cpu-68080/decoder/3dnow.md",
                        "core/cpu-68080/decoder-reading-rules.md"])
    text += ["## Summary", "", "The new FPU encoding of the current core: up to three "
             "operands, FP0-FP31, and the list of all instructions.", "",
             "## Details", "", FORMAT_MD, ""] + listing() + [""] + evidence("../../")
    text += ["## Differences from AmigaOS / AROS / 68060", "",
             "- The 68000-68060 and the 6888x don't have this encoding.", "",
             "## Do / Don't", "",
             "- DO use this encoding for all new FPU code (G, 2026-12-26).",
             "- DO use FP8-FP31 freely in your own loops: more registers let more "
             "results be under way at once.",
             "- DON'T put BANK on an FPU instruction (G, 2026-12-26).",
             "- DON'T use the .D size with a data register: it is for memory only.",
             "- DON'T use D8-D31 as an FPU operand: move the value to D0-D7 first."]
    out["fpu/fpu-format.md"] = tidy(text)
    text = frontmatter("68080 floating point unit", ["68080", "fpu", "float"],
                       [f"{OUT}/index.md", f"{OUT}/fpu/fpu-format.md",
                        "core/cpu-68080/fpu-performance-model.md",
                        "core/pitfalls/fpu-precision-and-rounding.md"])
    text += ["## Summary", "", "A fully pipelined FPU with 32 registers of 64 bits, "
             "FP0-FP31, and instructions with up to three operands.", "",
             "## Details", "", UNIT_MD, ""] + evidence("../")
    text += ["## Differences from AmigaOS / AROS / 68060", "",
             "- The 6888x and the FPUs of the 68040 and 68060 calculate with 80-bit "
             "floats and have 8 registers. The 68080 calculates with 64-bit floats "
             "and has 32.",
             "- Packed decimal is not implemented (as on the 68040 and 68060).", "",
             "## Do / Don't", "",
             "- DO put instructions that don't need the result behind a slow one.",
             "- DON'T depend on 80-bit results of a 6888x program.",
             "- DON'T use FMOVEM: use FstoreM and FloadM "
             "([fpu/floadm.md](fpu/floadm.md))."]
    out["fpu-unit.md"] = tidy(text)
    text = frontmatter("FDBcc: FP test, decrement and branch",
                       ["68080", "fpu", "fdbcc", "loop"],
                       [f"{OUT}/fpu-unit.md", f"{OUT}/fpu/fcmp.md"])
    text += ["## Summary", "", "Ends a loop on an FP condition or when the counter in "
             "Dn runs out. The 68080 adds FDBcc.L, with a 32-bit counter.", "",
             "## Details", "", FDBCC_MD, ""] + [
             "### Evidence", "", "| Claim | Source | Method |", "|---|---|---|",
             "| Operation and encoding | (official) | PRM, FDBcc page |",
             f"| FDBF.L counts with all 32 bits | (M, {MEASURED}) | "
             "`tools/v4/tests/fpu-new-forms`: 65539 rounds from a counter of $10002 |",
             "", "## Differences from AmigaOS / AROS / 68060", "",
             "- The 6888x and the 68040 have FDBcc.W only.", "",
             "## Do / Don't", "",
             "- DO count one less than the number of rounds, as with DBcc.",
             "- DO set the flags with FCMP or FTST of the new encoding "
             "([fcmp.md](fcmp.md))."]
    out["fpu/fdbcc-l.md"] = tidy(text)
    return out
