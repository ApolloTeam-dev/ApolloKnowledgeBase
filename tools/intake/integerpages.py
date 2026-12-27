"""The integer instruction pages of core/cpu-68080/prm/integer/, used by
prm68080.py.

The manual (AC68080PRM.odt) describes several cores at once: forms that the
current core does not have, encodings of older cores and register names that
are no longer used. So these pages are built from three sources, in this order
of rank:

1. encodings, names and availability: the core developer's decoder sheet, read
   from core/cpu-68080/decoder/int-*.md (cpudecoder.py makes those files, so
   run it first). An encoding is never typed here, and the words of an example
   are checked against the sheet;
2. the core developer's answers;
3. the manual, for what an instruction does.

As in ammxpages.py, an instruction that a new sheet drops or marks planned
disappears, and a new 68080 form that no page describes stops the converter. A
page with sheet=False describes something the sheet does not show: it is not
confirmed for the current core and stays in tools/cores_unconfirmed.txt."""
import glob
import os
import re

from ammxpages import CORE, LABEL, OUT, ROOT, SHEET_ODS, tidy

SHEETS = "core/cpu-68080/decoder/int-*.md"
MEASURED = "Core 12991"

SOURCES = [
    "Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods "
    "(core/cpu-68080/decoder/)",
    "Gunnar (core developer), answers on the new integer instructions, "
    "2026-12-04 to 2026-12-18 (relayed by WDrijver)",
    "Gunnar (core developer), addition to the coding guidelines: Coding style, "
    "relayed by WDrijver, 2026-12-26 "
    "(sources/official/coding-guidelines/additions.txt)",
    "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (update dec "
    "2026)",
]


def sheet_rows():
    """{name: (word 1, word 2, decoder file)} of what the core has."""
    rows = {}
    for path in sorted(glob.glob(os.path.join(ROOT, SHEETS))):
        with open(path, encoding="utf-8") as f:
            for ln in f:
                m = re.match(r"^\| ([^|]+) \| `([^`]+)` \| (?:`([^`]+)`)? ?\| "
                             r"([a-z ]+) \|", ln)
                if m and m.group(4).strip() in ("yes", "drawbacks"):
                    name = re.sub(r" \((AMMX|marked)\)", "", m.group(1))
                    # The sheet uses the name VMOVE16C twice: the second one is
                    # the word mask, as MOVE16CWM in the manual.
                    if name == "VMOVE16C" and m.group(2).startswith("0000 1100"):
                        name = "VMOVE16C.WM"
                    rows[name] = (m.group(2), m.group(3) or "",
                                  os.path.basename(path))
    return rows


ROWS = sheet_rows()


def fits(pattern, word):
    """True when the constant bits of a sheet pattern match the word."""
    bits = []
    for name, width, bit in re.findall(
            r"([A-Za-z0-9/*-]*[A-Za-z][A-Za-z0-9/*-]*)\((\d+)\)|([01A-Za-z])",
            pattern):
        bits += [bit] if bit else ["-"] * int(width)
    if len(bits) != 16:
        raise SystemExit(f"integerpages.py: cannot read the pattern {pattern}")
    return all(b not in "01" or int(b) == word >> (15 - i) & 1
               for i, b in enumerate(bits))


def dcw(key, text, w1, w2):
    """One example line in words, checked against the sheet."""
    if not (fits(ROWS[key][0], w1) and fits(ROWS[key][1], w2)):
        raise SystemExit(f"integerpages.py: {text} does not fit the sheet row {key}")
    return f"    dc.w    ${w1:04X},${w2:04X}      ; {text}"


CC_MOVE = "– * * 0 0"
CC_ALL = "* * * * *"
CC_CMP = "– * * * *"

F_EA = ("- `nEA`: every effective address except the double-indirect `([...])` "
        "modes (G). `AA` extends its register when it is a data register: 00 = "
        "D0-D7, 01 = D8-D15, 10 = D16-D23, 11 = D24-D31.")
F_B = "- `BB` extends `Reg-B` in the same way."
F_D = "- `D`: 0 = from `nEA` to the register, 1 = from the register to `nEA` (G)."
F_NOBANK = ("- It reaches D0-D31 by itself. BANK is not used on it (G, "
            "2026-12-26).")
F_VEA = ("- `nEA` and `EA-B` can be memory or, in mode 000, one of the vector "
         "registers V0-V31, not a data register (G, 2026-12-11). `AA` and `BB` "
         "extend that register number.")
NAMES = ("- An assembler can still want the old names: `e0`-`e23` for D8-D31 "
         "and `b0`-`b7` for A8-A15.")


class Page:
    """forms: rows (sheet key, syntax, operation). cc: X N Z V C or None.
    example: assembler lines, or (key, text, word 1, word 2) tuples."""

    def __init__(self, slug, title, summary, forms, cc, body, example, dos,
                 tags=(), diff=None, sheet=True, measured=False, encoding=()):
        self.slug, self.title, self.summary = slug, title, summary
        self.keys = [f[0] for f in forms]
        self.forms = [f for f in forms if not sheet or f[0] in ROWS]
        self.cc, self.body, self.dos = cc, body, dos
        self.example = [e for e in example
                        if isinstance(e, str) or e[0] in ROWS]
        self.tags, self.diff = list(tags), diff
        self.sheet, self.measured, self.encoding = sheet, measured, encoding


PAGES = [
    Page("addiw", "ADDIW.L: add an immediate word, extended to a long",
         "Sign-extends a word constant to a long and adds it to a long. One word "
         "shorter than ADDI.L.",
         [("ADDIW.L", "`ADDIW.L #<data>,<ea>`", "`<ea>` = `<ea>` + data")],
         CC_ALL, ["- For a data register D8-D31, put BANK in front."],
         ["    addiw.l #$8001,d0       ; $00123456 -> $0011B457"],
         ["- DO use a negative value to subtract: SUBIW.L does not exist."],
         ["immediate"], "- The 68020 has CALLM at this encoding."),
    Page("cmpiw", "CMPIW.L: compare with an immediate word, extended to a long",
         "Sign-extends a word constant to a long and compares a long with it. One "
         "word shorter than CMPI.L.",
         [("CMPIW.L", "`CMPIW.L #<data>,<ea>`", "flags of `<ea>` - data")],
         CC_CMP, ["- For a data register D8-D31, put BANK in front."],
         ["    cmpiw.l #1000,d0"],
         ["- DO use it for every long compare with a constant from -32768 to "
          "32767."], ["immediate", "compare"]),
    Page("moviw", "MOVIW.L: move an immediate word, extended to a long",
         "Sign-extends a word constant to a long and writes the long. The sheet "
         "calls it MOVI.W.",
         [("MOVI.W #im,(ea)", "`MOVIW.L #<data>,<ea>`", "`<ea>` = data")],
         CC_MOVE,
         ["- The destination field has the register first and the mode after it, "
          "as in every MOVE.",
          "- For a data register D8-D31, put BANK in front."],
         ["    moviw.l #-32477,d0      ; d0 = $FFFF8123"],
         ["- DO use MOVEQ for -128 to 127 into a data register: it is one word."],
         ["immediate", "move"]),
    Page("addq-bn", "ADDQ, SUBQ with A8-A15",
         "Adds 1 to 8 to one of the address registers A8-A15, or subtracts it.",
         [("ADDQ.L #,Bn", "`ADDQ.L #<data>,An`", "An = An + data"),
          ("SUBQ.L #,Bn", "`SUBQ.L #<data>,An`", "An = An - data")],
         None, ["- `REG(3)` is the register number minus 8. Data 0 means 8.", NAMES],
         ["    addq.l  #8,b1           ; A9 = A9 + 8"],
         ["- DON'T use A8-A15 in programs yet: they need more testing (G, "
          "2026-12-18)."], ["a8-a15", "subq"]),
    Page("cmp-bn", "CMP with A8-A15",
         "Compares a data register with one of the address registers A8-A15.",
         [("CMP.L Bn,Dn", "`CMP.L An,Dn`", "flags of Dn - An")],
         CC_CMP, ["- The low `REG(3)` is the address register number minus 8.", NAMES],
         ["    cmp.l   b1,d0           ; compare D0 with A9"],
         ["- DON'T use A8-A15 in programs yet: they need more testing (G, "
          "2026-12-18)."], ["a8-a15", "compare"]),
    Page("lea-bn", "LEA with A8-A15",
         "Loads an effective address into one of A8-A15, or copies A8-A15 to "
         "A0-A7.",
         [("LEA (ea),Bn", "`LEA <ea>,An`", "A8-A15 = the address"),
          ("LEA Bn,An", "`LEA (Am),An`", "A0-A7 = A8-A15")],
         None, ["- The field of a register A8-A15 holds its number minus 8.",
                "- A copy from one register of A8-A15 to another does not exist: go "
                "through A0-A7.", NAMES],
         ["    lea     1(a0),b1        ; A9 = A0 + 1",
          "    lea     (b1),a0         ; A0 = A9"],
         ["- DON'T use A8-A15 in programs yet: they need more testing (G, "
          "2026-12-18)."], ["a8-a15", "address"]),
    Page("move-bn", "MOVE.L and MOVEA.L with A8-A15",
         "Moves a long to or from one of A8-A15. The decoder sheet of the "
         "current core does not list these two forms.",
         [("MOVEA.L Bn", "`MOVEA.L <ea>,An`", "A8-A15 = `<ea>`"),
          ("MOVE.L Bn", "`MOVE.L An,<ea>`", "`<ea>` = A8-A15")],
         None, ["- `<ea>` cannot be an address register.",
                "- MOVE.L sets the condition codes as every MOVE; MOVEA.L doesn't.",
                NAMES],
         ["    move.l  (a0),b1         ; A9 = the long at (a0)",
          "    move.l  b1,(a0)         ; the long at (a0) = A9"],
         ["- DON'T use these forms in new code until the core developer confirms "
          "them: the sheet has LEA for A8-A15 ([lea-bn.md](lea-bn.md))."],
         ["a8-a15", "movea"], sheet=False,
         encoding=[("`MOVEA.L <ea>,An`", "`0001 An(3) 001 EA(6)`"),
                   ("`MOVE.L An,<ea>`", "`0001 REG(3) Mode(3) 001 An(3)`")]),
    Page("bank", "BANK: prefix for D8-D31",
         "A word in front of an old integer instruction that gives it the extra "
         "register bits for D8-D31.",
         [("BANK", "written by the assembler", "the next instruction uses the "
           "extra register bits")],
         None,
         ["The word is `0111 ccc1 00CC AABB`:", "",
          "| Field | Bits | What it does |", "|---|---|---|",
          "| AA | 3-2 | extends the source data register |",
          "| BB | 1-0 | extends the destination data register |",
          "| ccc, CC | 11-9, 5-4 | third operand; leave 0 |", "",
          "| AA or BB | Data register |", "|---|---|", "| 00 | D0-D7 |",
          "| 01 | D8-D15 |", "| 10 | D16-D23 |", "| 11 | D24-D31 |", "",
          "- With one register operand (also the counter of DBcc) BB selects it. "
          "Set AA to the same value.",
          "- BANK costs no time, only 2 bytes (G, 2026-12-26).",
          "- The whole rule set is in [bank-prefix.md](../../bank-prefix.md)."],
         ["    dc.w    $7105           ; BANK, AA = BB = 01",
          "    tst.l   d1              ; tests D9"],
         ["- DO use it on old integer instructions only. MOVS, MOVZ, MOVE2, MOVEH, "
          "MOVEX, MUL.L and DIV.L have their own AA and BB fields (G, 2026-12-26).",
          "- DON'T put it on an AMMX or FPU instruction (G, 2026-12-26).",
          "- DON'T use the third operand yet (G, 2026-12-26: \"ignore this now\").",
          "- DON'T use D8-D31 as an index register (G, 2026-12-18)."],
         ["registers", "prefix"]),
    Page("bcc-s-plus", "Bcc.S+, BRA.S+, BSR.S+: short branch with double range",
         "An odd displacement byte in a short branch doubles its range. The "
         "decoder sheet of the current core does not mention this form.",
         [("Bcc.S+", "`Bcc.S+ <label>`", "branch when the condition is true"),
          ("BRA.S+", "`BRA.S+ <label>`", "branch always"),
          ("BSR.S+", "`BSR.S+ <label>`", "call")],
         None,
         ["| Displacement byte | Real displacement |", "|---|---|",
          "| `0xxx xxx1` | `0000 0000 1xxx xxx0`: 128 to 254 |",
          "| `1xxx xxx1` | `1111 1111 0xxx xxx0`: -256 to -132 |", "",
          "- -130 is not possible: its byte would be $FF, which means Bcc.L.",
          "- An even byte is the normal short branch, -128 to 126."],
         [], ["- DON'T write it by hand. Let the assembler choose the size of a "
              "branch."], ["branch", "bra", "bsr"], sheet=False,
         encoding=[("`Bcc.S+`", "`0110 cc(4) displacement(7) 1`"),
                   ("`BRA.S+`", "`0110 0000 displacement(7) 1`"),
                   ("`BSR.S+`", "`0110 0001 displacement(7) 1`")]),
    Page("dbcc-l", "DBcc.L: loop with a 32-bit counter",
         "DBcc that counts with all 32 bits of Dn. DBF.L is the usual form, also "
         "written DBRA.L.",
         [("DBF.L", "`DBF.L Dn,<label>`", "Dn = Dn - 1; branch unless Dn is -1"),
          ("DBCC.L", "`DBcc.L Dn,<label>`", "when the condition is false: the same "
           "as DBF.L; when it is true: go on")],
         None,
         ["- Bit 0 of the displacement word selects the long counter. Displacements "
          "are always even, so the bit is free; the real displacement has bit 0 = 0.",
          "- For a counter in D8-D31, put BANK in front, with AA and BB the same.",
          "- DBF.L can also run in the 2nd and 3rd pipe, the other conditions "
          "can't."],
         [".loop:", "    clr.l   (a0)+", "    dbra.l  d0,.loop        ; D0 + 1 rounds"],
         ["- DO count one less than the number of rounds.",
          "- DO close counted loops with it, see [close-loops-with-dbra.md]"
          "(../../../best-practices/close-loops-with-dbra.md)."],
         ["loop", "dbra"], "- The 68000-68060 have DBcc.W only: 65536 rounds at "
         "most."),
    Page("clr8", "CLR8, CLR16: clear 8 or 16 bytes",
         "Clears 8 or 16 bytes of memory with one instruction.",
         [("CLR8", "`CLR8 <nea>`", "8 bytes = 0"),
          ("CLR16", "`CLR16 <nea>`", "16 bytes = 0")],
         None,
         [F_EA, "- (An)+ and -(An) move the pointer by 8 or 16 (G, 2026-12-04).",
          "- The condition codes do not change, unlike with CLR.L.",
          "- With d16(An) an earlier core cleared the wrong address (G, 2026-12-05). "
          "Whether this core has the fix is not known: use (An) or (An)+."],
         [("CLR8", "clr8 (a0)+", 0x0E18, 0x081E),
          ("CLR16", "clr16 (a0)+", 0x0E58, 0x081E)],
         ["- DO use CLR16 for a block and CLR8 for a rest of 8 bytes (G, "
          "coding guidelines).",
          "- DON'T use a data register as destination: the manual says that form "
          "is not validated."], ["memory", "clear"]),
    Page("divs-divu", "DIVS.L, DIVU.L with D0-D31",
         "The 68020 divide, with register fields that reach all 32 data registers.",
         [("DIVU 32/32 => 32:32", "`DIVU.L <ea>,Dq`, `DIVUL.L <ea>,Dr:Dq`",
           "32 / 32 bits, unsigned"),
          ("DIVU 64/32 => 32:32", "`DIVU.L <ea>,Dr:Dq`", "Dr:Dq / 32 bits, unsigned"),
          ("DIVS 32/32 => 32:32", "`DIVS.L <ea>,Dq`, `DIVSL.L <ea>,Dr:Dq`",
           "32 / 32 bits, signed"),
          ("DIVS 64/32 => 32:32", "`DIVS.L <ea>,Dr:Dq`", "Dr:Dq / 32 bits, signed")],
         "– * * * 0",
         ["- Dq is the quotient, Dr the remainder.",
          "- `AA` extends the register of `EA` and `LL` extends Dq: 00 = D0-D7, 01 = "
          "D8-D15, 10 = D16-D23, 11 = D24-D31. Dr is a 5-bit number in bits 4-0.",
          F_NOBANK, "- Division by zero causes the zero-divide trap."],
         ["    divu.l  d1,d2:d0        ; d2:d0 / d1: quotient d0, remainder d2"],
         ["- DO read the remainder from Dr instead of a second divide."],
         ["divide"], "- The 68020 has these instructions for D0-D7. With AA = LL = "
         "00 and Dr below 8 the words are the same."),
    Page("muls-mulu", "MULS.L, MULU.L with D0-D31",
         "The 68020 multiply, with register fields that reach all 32 data "
         "registers.",
         [("MULU 32*32 => 32", "`MULU.L <ea>,Dl`", "low 32 bits, unsigned"),
          ("MULU 32*32 => 64", "`MULU.L <ea>,Dh:Dl`", "64 bits, unsigned"),
          ("MULS 32*32 => 32", "`MULS.L <ea>,Dl`", "low 32 bits, signed"),
          ("MULS 32*32 => 64", "`MULS.L <ea>,Dh:Dl`", "64 bits, signed")],
         "– * * * 0",
         ["- Dh is the high long of the result, Dl the low long.",
          "- `AA` extends the register of `EA` and `LL` extends Dl: 00 = D0-D7, 01 = "
          "D8-D15, 10 = D16-D23, 11 = D24-D31. Dh is a 5-bit number in bits 4-0.",
          F_NOBANK],
         ["    mulu.l  d1,d2:d0        ; d2:d0 = d0 x d1"],
         ["- DO use MULS.W or MULU.W when 16 x 16 bits is enough: 2 bytes shorter."],
         ["multiply"], "- The 68020 has these instructions for D0-D7. With AA = LL = "
         "00 and Dh below 8 the words are the same. The 68060 has no 64-bit "
         "result."),
    Page("extub-extuw", "EXTUB.L, EXTUW.L: extend with zeros",
         "Clears the upper 24 or 16 bits of a data register.",
         [("EXTUB.L", "`EXTUB.L Dn`", "Dn = the low byte of Dn, unsigned"),
          ("EXTUw.L", "`EXTUW.L Dn`", "Dn = the low word of Dn, unsigned")],
         "– 0 * 0 0", ["- For a register D8-D31, put BANK in front."],
         ["    extub.l d0              ; $123456E3 -> $000000E3"],
         ["- DO use MOVZ to load and extend at once ([movz.md](movz.md))."],
         ["extend"]),
    Page("mac", "MAAC, MSAC, MAAAC, MASAC, MSSAC: multiply and accumulate",
         "Multiplies two signed longs and adds the upper part of the 64-bit product to "
         "one or both accumulators, or subtracts it.",
         [("MAAC.L 32*32 => 64", "`MAAC <nea>,Dn,accA`", "accA + product"),
          ("MSAC.L 32*32 => 64", "`MSAC <nea>,Dn,accA`", "accA - product"),
          ("MAAAC.L 32*32 => 64", "`MAAAC <nea>,Dn,accA,accB`",
           "accA + product, accB + product"),
          ("MASAC.L 32*32 => 64", "`MASAC <nea>,Dn,accA,accB`",
           "accA + product, accB - product"),
          ("MSSAC.L 32*32 => 64", "`MSSAC <nea>,Dn,accA,accB`",
           "accA - product, accB - product")],
         None,
         [F_EA, "- `LL` extends the register of Dn in the same way.",
          "- Bit 0 (`A`) and bit 4 (`B`) of word 2 name the accumulators, 0 = ACC0 "
          "and 1 = ACC1. MAAC and MSAC have the same accumulator in both.",
          "- Bits 3-2 (`<<>>`): 00 = no shift, 01 = product x 2 (`<<`), 11 = "
          "product / 2 (`>>`).",
          "- The sheet has a word mode: a `w` in bit 1 (\"w=word mode\") and in bit "
          "15 (\"pick low/high halve of reg\"). It says no more about it. For 32 x "
          "32 bits both are 0.",
          "- An accumulator has 48 bits: 8 for overflow, then bits 63-32 of the "
          "product, then bits 31-24 for precision. The other 24 bits of the product "
          "are lost.",
          "- Read an accumulator with MOVEC: ACC0 is $81C, ACC1 is $81D (G, "
          "2026-12-18). Reading clears it, so write the value back to keep it.",
          F_NOBANK],
         ["    masac   d1,d2,acc0,acc1     ; acc0 + d1 x d2, acc1 - d1 x d2",
          "    masac   d1,d2<<,acc0,acc1   ; the same with the product x 2"],
         ["- DO save and restore ACC0 and ACC1 in a task switch.",
          "- DON'T read an accumulator twice: the second read gives 0."],
         ["maac", "msac", "dsp", "accumulator"]),
    Page("move-sr", "MOVE from SR in user mode, and SR bit 11",
         "User programs may read SR, and may set or clear bit 11 of it, the Apollo "
         "bit.",
         [("MOVE from SR", "`MOVE.W SR,<ea>`", "`<ea>` = SR"),
          ("ORI to SR", "`ORI #$800,SR`", "sets the Apollo bit"),
          ("ANDI to SR", "`ANDI #$F7FF,SR`", "clears the Apollo bit")],
         None, ["- A change of any other SR bit in user mode still gives a "
                "privilege violation.",
                "- That user mode may do this is from the manual; the decoder sheet "
                "has the encodings only.",
                "- What the bit does: [apollo-bit.md](../apollo-bit.md)."],
         ["    move.w  sr,d0", "    ori.w   #$800,sr"],
         ["- DON'T write other SR bits in user mode."],
         ["sr", "apollo-bit"], "- MOVE from SR is privileged on the 68010-68060. "
         "The 68000 allows it in user mode.", sheet=False),
    Page("move16", "VMOVE8, VMOVE16: move 8 or 16 bytes",
         "Moves 8 or 16 bytes between memory and memory, or between memory and a "
         "vector register, with any alignment. The manual and the coding "
         "guidelines call them MOVE8 and MOVE16.",
         [("VMOVE8", "`MOVE8 <nea>,<nea>`", "8 bytes"),
          ("VMOVE16", "`MOVE16 <nea>,<nea>`", "16 bytes")],
         None,
         [F_VEA, "",
          "| Operand | Modes (G, 2026-12-06) |", "|---|---|",
          "| Source | V0-V31, (An), (An)+, -(An), d16(An), abs.L |",
          "| Destination | V0-V31, (An), (An)+, -(An) |", "",
          "- There is no alignment rule.",
          "- The five MOVE16 forms of the 68040 ($F6xx) also work, see "
          "[int-e-f.md](../../decoder/int-e-f.md)."],
         [("VMOVE16", "move16 (a0)+,(a1)+", 0x0ED8, 0x5419),
          ("VMOVE16", "move16 v20,(a0)+", 0x0EC4, 0x5618),
          ("VMOVE16", "move16 (a0)+,v20", 0x0ED8, 0x5484),
          ("VMOVE8", "move8 (a0)+,(a1)+", 0x0ED8, 0x4419)],
         ["- DO use MOVE16 for copies (G, coding guidelines), and "
          "[MOVE16C](move16c.md) for the rest below 16 bytes.",
          "- DON'T use d16(An) as the destination (G, 2026-12-06).",
          "- DON'T expect a data register: mode 000 is a vector register."],
         ["vmove16", "vmove8", "copy", "memory"], "- The 68040 and 68060 have "
         "MOVE16 with aligned 16-byte blocks only, and only with (An), (An)+ and "
         "absolute addresses."),
    Page("move16bm-wm", "VMOVE16.BM, VMOVE16.WM: masked move of 16 bytes",
         "Copies 16 bytes and skips the transparent pixels of the source: a cookie "
         "cut without a mask. The manual calls them MOVE16BM and MOVE16WM.",
         [("VMOVE16.bm", "`MOVE16BM <nea>,<nea>`", "writes every byte that is not 0"),
          ("VMOVE16.wm", "`MOVE16WM <nea>,<nea>`", "writes every word that is not "
           "$F18F")],
         None,
         [F_VEA, "- With a register as destination nothing is masked: all 16 bytes "
          "are written."],
         [("VMOVE16.bm", "move16bm (a0)+,(a1)+", 0x0ED8, 0xC419),
          ("VMOVE16.wm", "move16wm (a0)+,(a1)+", 0x0ED8, 0xD419)],
         ["- DO use them to draw game graphics: byte pixels with colour 0, or 16-bit "
          "pixels with $F18F, as the transparent colour (G, coding guidelines).",
          "- DON'T use d16(An) as the destination (G, 2026-12-06)."],
         ["vmove16", "mask", "graphics", "cookie-cut"]),
    Page("move16c", "VMOVE16C: move 0 to 16 bytes",
         "Moves as many bytes as a data register says. Made for the rest of a "
         "copy. The manual calls it MOVE16C.",
         [("VMOVE16C", "`MOVE16C Dn,<nea>,<nea>`", "Dn bytes")],
         None,
         [F_VEA, "- `Reg-count(5)`: the count register D0-D31, with its highest bit "
          "in bit 11 and the low four bits in bits 15-12.",
          "- A count of 0 to 15 copies that many bytes. **Every larger count copies "
          f"16 bytes** (M, {MEASURED}). The manual says that the count is modulo 16; "
          "that is wrong on this core."],
         [("VMOVE16C", "move16c d0,(a0),(a1)", 0x04D0, 0x0411)],
         ["- DO mask the count to 0-15 when a loop counts the remaining bytes.",
          "- DON'T use (An)+ or -(An): the manual does not allow them.",
          "- DON'T use a data register as source or destination."],
         ["vmove16c", "copy", "count"], measured=True),
    Page("move16cbm-wm", "VMOVE16C with byte or word mask",
         "Masked move of less than 16 bytes: the rest of a line of game graphics. "
         "The manual calls them MOVE16CBM and MOVE16CWM.",
         [("VMOVE16C.BM", "`MOVE16CBM Dn,<nea>,<nea>`", "writes the bytes below the "
           "count that are not 0"),
          ("VMOVE16C.WM", "`MOVE16CWM Dn,<nea>,<nea>`", "writes the bytes below the "
           "count whose word is not $F18F")],
         None,
         [F_VEA, "- `Reg-count(5)`: the count register D0-D31, with its highest bit "
          "in bit 11 and the low four bits in bits 15-12.",
          "- In the sheet both VMOVE16C rows have the same name; $0CC0 is the one "
          "with the word mask."],
         [("VMOVE16C.BM", "move16cbm d0,(a0),(a1)", 0x0AD0, 0x0411),
          ("VMOVE16C.WM", "move16cwm d0,(a0),(a1)", 0x0CD0, 0x0411)],
         ["- DO keep the count between 0 and 15.",
          "- DON'T use (An)+ or -(An): the manual does not allow them.",
          "- DON'T use a data register as source or destination."],
         ["vmove16c", "mask", "graphics"]),
    Page("move2", "MOVE2: move two registers",
         "Loads two registers from memory, or stores two, with one instruction.",
         [("MOVE2.B", "`MOVE2.B <nea>,Rb:Rc`, `MOVE2.B Rb:Rc,<nea>`", "2 bytes"),
          ("MOVE2.W", "`MOVE2.W <nea>,Rb:Rc`, `MOVE2.W Rb:Rc,<nea>`", "2 words"),
          ("MOVE2.L", "`MOVE2.L <nea>,Rb:Rc`, `MOVE2.L Rb:Rc,<nea>`", "2 longs")],
         "– * * 0 0",
         [F_EA, "- `BB` and `CC` extend `Reg-B` and `Reg-C`. These 4-bit fields "
          "name a data register (0-7) or an address register (8-15).", F_D,
          "- Rb is at the lower address.",
          "- The flags are meant to be those of two MOVEs in address order. A write "
          "to an address register sets none. The core developer has reported a "
          "fault here (G, 2026-12-05).", F_NOBANK],
         ["    move2.w (a0),d2:d3      ; d2 = first word, d3 = second word"],
         ["- DO use a memory operand: other modes give unexpected results.",
          "- DON'T branch on its flags."], ["pair"]),
    Page("movec", "MOVEC: counters, accumulators and PCR",
         "The control registers that the 68080 adds. User programs may read them.",
         [("MOVEC to CR", "`MOVEC Rc,Rn` ($4E7A)", "Rn = Rc"),
          ("MOVEC from CR", "`MOVEC Rn,Rc` ($4E7B)", "Rc = Rn, supervisor mode only")],
         None,
         ["- The sheet has the two names the other way round. $4E7A reads a control "
          "register, as on the 68010.",
          "- `Reg-B(4)`: D0-D7 are 0-7, A0-A7 are 8-15. Bits 11-0 are Rc.", "",
          "| Rc | Name | Meaning |", "|---|---|---|",
          "| $808 | PCR | processor configuration, see below |",
          "| $809 | CCC | clock cycle counter |",
          "| $80A | IEP1 | instructions executed in pipe 1 |",
          "| $80B | IEP2 | instructions executed in pipe 2 |",
          "| $00C | IEP3 | instructions executed in pipe 3 |",
          "| $81C | ACC0 | accumulator of the MAC instructions; a read clears it |",
          "| $81D | ACC1 | the second one; a read clears it |", "",
          "| PCR bits | Meaning |", "|---|---|",
          "| 31-16 | $0440: a 68080 (the 68060 has $0430) |",
          "| 15-8 | revision, 1 on the V4 |",
          "| 7, 6 | slow mode: 10 = as an A500, 11 = as an A1200, 01 = as an A3000 |",
          "| 1 | 1 = FPU off |", "| 0 | 1 = more than one pipe |", "",
          "- The ID and the revision are read only."],
         ["    movec   ccc,d0          ; the cycle counter"],
         ["- DO measure code with CCC, see "
          "[performance-counters.md](../../performance-counters.md).",
          "- DON'T write a control register in user mode."],
         ["ccc", "pcr", "counters"], "- MOVEC is fully privileged on the "
         "68010-68060, and they don't have these registers, except PCR on the "
         "68060.", sheet=False),
    Page("moveh", "MOVEH.W: move the high word of a register",
         "Moves bits 31-16 of a register to or from a word.",
         [("MOVEH.W", "`MOVEH.W <nea>,Rb`, `MOVEH.W Rb,<nea>`",
           "between a word and bits 31-16 of Rb")],
         CC_MOVE, [F_EA, F_B, F_D, F_NOBANK],
         ["    moveh.w d3,(a1)+        ; $12345678: writes $1234"],
         ["- DO use it in place of SWAP + MOVE.W + SWAP."], ["swap"]),
    Page("movex", "MOVEX: move and swap the byte order",
         "Moves a word or long and reverses its bytes: little-endian to big-endian "
         "and back.",
         [("MOVEX.W", "`MOVEX.W <nea>,Rb`, `MOVEX.W Rb,<nea>`", "2 bytes reversed"),
          ("MOVEX.L", "`MOVEX.L <nea>,Rb`, `MOVEX.L Rb,<nea>`", "4 bytes reversed")],
         CC_MOVE, [F_EA, F_B, F_D, F_NOBANK],
         ["    movex.l (a0)+,d0        ; bytes 00 11 22 33 -> d0 = $33221100"],
         ["- DO read and write little-endian file and network data with it."],
         ["endian", "byte-order"]),
    Page("movs", "MOVS: load with sign extension",
         "Loads a byte or word and sign-extends it to a long.",
         [("MOVS.B", "`MOVS.B <nea>,Dn`", "Dn = the signed byte"),
          ("MOVS.W", "`MOVS.W <nea>,Dn`", "Dn = the signed word")],
         CC_MOVE, [F_EA, F_B, F_D, "- With D = 1 the destination is written as a "
                   "long.", F_NOBANK],
         ["    movs.b  (a0)+,d1        ; $C4 -> $FFFFFFC4"],
         ["- DO use it in place of MOVE + EXT: one instruction, any of D0-D31."],
         ["extend", "load"]),
    Page("movz", "MOVZ: load with zero extension",
         "Loads a byte or word and fills the rest of the long with zeros.",
         [("MOVZ.B", "`MOVZ.B <nea>,Dn`", "Dn = the unsigned byte"),
          ("MOVZ.W", "`MOVZ.W <nea>,Dn`", "Dn = the unsigned word")],
         "– 0 * 0 0", [F_EA, F_B, F_D, "- With D = 1 the destination is written as a "
                       "long.", F_NOBANK],
         ["    movz.b  (a0)+,d1        ; $C4 -> $000000C4"],
         ["- DO use it in place of MOVEQ #0 + MOVE.B: one instruction, any of "
          "D0-D31."], ["extend", "load"]),
    Page("perm", "PERM: pick four bytes from two registers",
         "Builds a long from any four of the eight bytes of two registers.",
         [("PERM #im,A.B", "`PERM #<order>,Ra,Rb`", "Rb = four bytes of Ra and Rb")],
         None,
         ["- `REG-A(4)` and `Reg-B(4)`: 0-7 = D0-D7, 8-15 = A0-A7.",
          "- `Perm(12)` holds four 3-bit numbers, the first one in bits 11-9 for the "
          "highest byte. Bytes 0-3 are Ra from high to low, bytes 4-7 are Rb.",
          "- For D8-D31, put BANK in front. BANK does not reach address registers "
          "here: they turn into data registers."],
         ["    perm    #@3325,d0,d1    ; $00112233, $44556677 -> d1 = $33332255"],
         ["- DO use it for byte shuffles that would take several shifts and swaps."],
         ["bytes", "shuffle"]),
]


def describe(keys):
    files = sorted({ROWS[k][2] for k in keys})
    return ", ".join(f"[{f}](../../decoder/{f})" for f in files)


def frontmatter(p):
    basis = "core-developer, measured, official" if p.measured else \
        "core-developer, official"
    tags = ["68080", "integer"] + sorted({p.slug.split("-")[0], *p.tags})
    out = ["---", f'title: "{p.title}"', "type: reference", "owner: WDrijver",
           "status: draft", "origin: official", f"basis: [{basis}]"]
    if p.measured:
        out.append(f'measured_on: "{MEASURED}"')
    out += ["components: [cpu-68080]", "applies_to:",
            f"  core: {LABEL}" if p.sheet else '  core: "any"', "  os: [any]"]
    if p.sheet:
        out.append(f'confirmed_on: "{CORE}"')
    out += [f"tags: [{', '.join(tags)}]", "related:", f"  - {OUT}/index.md",
            f"  - {OUT}/integer-unit.md", "sources:"]
    out += [f'  - "{s}"' for s in SOURCES]
    out += [f"generated_from: {SHEET_ODS}", "---", "",
            "<!-- GENERATED by tools/intake/prm68080.py (integerpages.py) from "
            f"{SHEET_ODS}. Do not edit: change integerpages.py and regenerate. -->",
            ""]
    return out


def render(p):
    out = frontmatter(p) + ["## Summary", "", p.summary, "", "## Details", "",
                            "| Syntax | Result |", "|---|---|"]
    out += [f"| {s} | {op} |" for _, s, op in p.forms]
    if p.cc:
        out += ["", "### Condition codes", "", "| X | N | Z | V | C |",
                "|---|---|---|---|---|", "| " + " | ".join(p.cc.split()) + " |"]
    else:
        out += ["", "The condition codes do not change."] \
            if p.slug not in ("move-bn", "bank", "move-sr") else []
    out += ["", "### Encoding", ""]
    if p.encoding:
        out += ["| Instruction | Word 1 |", "|---|---|"]
        out += [f"| {a} | {b} |" for a, b in p.encoding]
    else:
        out += ["| Sheet name | Word 1 | Word 2 |", "|---|---|---|"]
        out += [f"| {k} | `{ROWS[k][0]}` | "
                + (f"`{ROWS[k][1]}`" if ROWS[k][1] else "") + " |"
                for k, *_ in p.forms]
    out += [""] + p.body + [""]
    if p.example:
        lines = [e if isinstance(e, str) else dcw(*e) for e in p.example]
        out += ["### Example", "", "```asm"] + lines + ["```", ""]
    out += ["### Evidence", "", "| Claim | Source | Method |", "|---|---|---|"]
    if p.encoding:
        out += ["| Everything on this page | (official) | PRM. **Not confirmed for "
                f"{CORE}**: the decoder sheet does not show it |"]
    else:
        out += ["| Encoding and availability | (G) | Decoder sheet, "
                f"{describe([k for k, *_ in p.forms])} |",
                "| What it does, unless marked otherwise | (official) | PRM |"]
        if not p.sheet:
            out += ["| Use in user mode | (official) | PRM. **Not confirmed for "
                    f"{CORE}** |"]
    if p.measured:
        out += [f"| Counts above 15 copy 16 bytes | (M, {MEASURED}) | Test on a V4 "
                "UniCorn |"]
    out += ["", "## Differences from AmigaOS / AROS / 68060", "",
            p.diff or "- The 68000-68060 don't have this.", "",
            "## Do / Don't", ""] + p.dos
    return f"integer/{p.slug}.md", tidy(out)


def listing(prefix=""):
    out = ["| Instruction | Result | Page |", "|---|---|---|"]
    for p in PAGES:
        for _, s, op in p.forms:
            out.append(f"| {s} | {op} | [{p.slug}.md]({prefix}{p.slug}.md) |")
    return out


def files():
    known = {k for p in PAGES for k in p.keys}
    new = sorted(k for k, r in ROWS.items() if "nEA" in r[0] and k not in known)
    if new:
        raise SystemExit("integerpages.py: the decoder sheet has instructions that "
                         f"no page describes: {', '.join(new)}")
    return dict(render(p) for p in PAGES if p.forms)
