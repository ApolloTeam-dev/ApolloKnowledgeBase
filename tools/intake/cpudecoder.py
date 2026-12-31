#!/usr/bin/env python3
"""Document intake: convert Gunnar's 68080 decoder sheet
(sources/official/cpu-decoder/decoder_cpu.ods) into core/cpu-68080/decoder/.

  cpudecoder.py           regenerate core/cpu-68080/decoder/
  cpudecoder.py --check   exit 1 if the generated files are out of date
  cpudecoder.py --core    print the core number and where it came from

The sheet is leading (CONTRIBUTING.md section 11). Never edit the generated
files: change the original, or this script, and regenerate. Uses only the
Python standard library.

The original is a spreadsheet with four sheets (INT, NEWFPU, AMMX, old FPU;
before 2026-12-25 NEWFPU was called 3DNOW, before 2026-12-26 "old FPU" was
FPU: see TABS), one row per instruction form: the bits of the first opcode word and of the
extension word, plus two colour columns. Each release of the sheet belongs
to one core release. Newer sheets name it in a header ("Core
12889"); the script reads it from there. For a sheet without that header the
"core" of the document in sources/official/watch.json counts (set by hand, for
this version of the sheet only), and without that the test core in
tools/cores.json. Legend (Gunnar, 2026-12-02):
- grey background in the "1st p" column: planned, not yet implemented in
  that core; no grey: implemented;
- green background in the "2nd pipe" column: the instruction can also run
  in the second pipe (on cores with 3 pipes: second and third).
AMMX legend (Gunnar, 2026-12-17), for the AMMX sheet's "128" and "1st p"
columns:
- red in the "128" column: the new 128-bit form; use these;
- dark green in the "1st p" column, not red: becomes 128-bit (red) in a
  coming update;
- light green in the "1st p" column: discontinued, will be dropped from
  the instruction set.
Since 2026-12-20 the AMMX sheet has no "128" column and the colours mean
something else; see STATUS_LEGEND. The layout of the AMMX sheet decides which
legend applies (NEW_LEGEND). The pipe columns are found by their header, as
the sheet of 2026-12-26 has one more ("3rd pipe") than the ones before it.
"""
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SOURCE = "sources/official/cpu-decoder/decoder_cpu.ods"
OUTDIR = "core/cpu-68080/decoder"
OWNER = "WDrijver"
URL = "http://www.apollo-core.com/ALPHA/decoder_cpu.ods"


def watched():
    """This original's entry in sources/official/watch.json."""
    with open(os.path.join(ROOT, "sources/official/watch.json"), encoding="utf-8") as f:
        for d in json.load(f)["documents"]:
            if d["path"] == SOURCE:
                return d
    raise SystemExit(f"{SOURCE} is not listed in sources/official/watch.json")


def retrieved():
    """The date the current original was fetched."""
    return watched()["retrieved"]


def noted_core():
    """The core number a maintainer noted for this version of the sheet, or None."""
    core = watched().get("core")
    if core is None:
        return None
    m = re.fullmatch(r"Core (\d{5})", core)
    if not m:
        raise SystemExit(f"core in watch.json is {core!r}, not 'Core NNNNN'")
    return m.group(1)


LEGEND_SRC = ("Gunnar (core developer), explanation of the decoder sheet's colours, "
              "2026-12-02 (relayed by WDrijver)")
AMMX_LEGEND_SRC = ("Gunnar (core developer), explanation of the AMMX sheet's red and green colours "
                   "(128-bit, coming, discontinued), 2026-12-17 (relayed by WDrijver)")

STATUS_LEGEND_SRC = ("Gunnar (core developer), colour legend of the decoder sheet, "
                     "2026-12-20 (relayed by WDrijver)")

# The names each sheet has had, newest first. tools/watch/gunnar_docs.py uses
# this too, to refuse a file that misses one of them.
TABS = {
    "INT": ("INT",),
    "NEWFPU": ("NEWFPU", "3DNOW"),
    "AMMX": ("AMMX",),
    "FPU": ("old FPU", "FPU"),
}

T = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
X = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
S = "urn:oasis:names:tc:opendocument:xmlns:style:1.0"
F = "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"
GREEN = {"#669900"}


def rgb(c):
    m = re.match(r"#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$", c or "")
    return tuple(int(x, 16) for x in m.groups()) if m else None


def red(c):
    v = rgb(c)
    return bool(v) and v[0] >= v[1] + 0x40 and v[0] >= v[2] + 0x40


def green(c):
    """'dark' or 'light' for a green background, else None."""
    v = rgb(c)
    if not v or not (v[1] > v[0] + 0x10 and v[1] > v[2] + 0x10):
        return None
    return "light" if min(v) >= 0x80 else "dark"


def grey(c):
    """A grey background: equal R, G and B, darker than the table's light fills."""
    m = re.match(r"#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$", c or "")
    return bool(m) and m.group(1) == m.group(2) == m.group(3) and int(m.group(1), 16) <= 0xb2


# ------------------------------------------------------------ the original

def sheets():
    """{sheet name: [row, ...]}, a row being a list of cells by column:
    (text, background, span) for a cell, None for a covered (merged) cell."""
    with zipfile.ZipFile(os.path.join(ROOT, SOURCE)) as z:
        root = ET.fromstring(z.read("content.xml"))
    bg = {}
    for st in root.iter(f"{{{S}}}style"):
        for p in st.iter(f"{{{S}}}table-cell-properties"):
            c = p.get(f"{{{F}}}background-color")
            if c and c != "transparent":
                bg[st.get(f"{{{S}}}name")] = c.lower()
    out = {}
    for sh in root.iter(f"{{{T}}}table"):
        # A cell without a style of its own takes its column's default style
        # (the AMMX "1st p" column is dark green that way).
        coldef = []
        for col in sh.iter(f"{{{T}}}table-column"):
            n = int(col.get(f"{{{T}}}number-columns-repeated", "1"))
            coldef += [col.get(f"{{{T}}}default-cell-style-name")] * min(n, 64)
        rows = []
        for r in sh.iter(f"{{{T}}}table-row"):
            cells = []
            for c in r:
                n = int(c.get(f"{{{T}}}number-columns-repeated", "1"))
                if n > 64:          # the filler to the end of the sheet
                    break
                if c.tag == f"{{{T}}}covered-table-cell":
                    cells += [None] * n
                    continue
                text = " ".join("".join(p.itertext()) for p in c.findall(f"{{{X}}}p")).strip()
                span = int(c.get(f"{{{T}}}number-columns-spanned", "1"))
                for _ in range(n):
                    i = len(cells)
                    style = c.get(f"{{{T}}}style-name") or (coldef[i] if i < len(coldef) else None)
                    cells.append((text, bg.get(style), span))
            rows.append(cells)
        out[sh.get(f"{{{T}}}name")] = rows
    return out


# The core release a sheet names in its header, e.g. "Core 12889",
# "Core release: 12889" or "CORE 12889"; looked for in the first rows of
# every sheet.
CORE_HEADER = re.compile(r"\bcore\b(?:[\s_-]*release)?\s*[:#=]?\s*(\d{5})\b", re.I)
HEADER_ROWS = 10


def sheet_core(sh):
    """The core number the sheet names in its header, or None."""
    found = {m for rows in sh.values() for cells in rows[:HEADER_ROWS]
             for c in cells if c for m in CORE_HEADER.findall(c[0])}
    if len(found) > 1:
        raise SystemExit(f"the sheet names more than one core: {sorted(found)}")
    return found.pop() if found else None


def covered():
    """The covered core this sheet belongs to: (label, entry of cores.json)."""
    with open(os.path.join(ROOT, "tools/cores.json"), encoding="utf-8") as f:
        cores = json.load(f)
    slots = [("alpha-beta", cores["test"]), ("official", cores["official"])]
    slots = [(label, c) for label, c in slots if c]
    for label, c in slots:
        if CORE_NUMBER in (c["core"].split()[1], (c.get("reports") or c["core"]).split()[1]):
            return label, c
    if CORE_NUMBER:
        # Never label a page for a core that nobody declared.
        raise SystemExit(f"the sheet belongs to Core {CORE_NUMBER}, which tools/cores.json "
                         "does not cover")
    return slots[0]


def tab(sh, key):
    """The name that the sheet TABS calls key has in this original."""
    for name in TABS[key]:
        if name in sh:
            return name
    raise SystemExit(f"sheet {' or '.join(TABS[key])} missing; the original has "
                     + ", ".join(sh))


SHEETS = sheets()
DNOW = tab(SHEETS, "NEWFPU")
CORE_NUMBER = sheet_core(SHEETS)
CORE_FROM = "sheet header"
if not CORE_NUMBER:
    CORE_NUMBER = noted_core()
    CORE_FROM = ("core in sources/official/watch.json: the sheet itself names none, "
                 "and the core developer has not confirmed the number")
LABEL, _CORE = covered()
if not CORE_NUMBER:
    CORE_FROM = "tools/cores.json: the sheet names none"
CONFIRMED = _CORE["core"]
CORE_RELEASE = CONFIRMED + (f" ({_CORE['level']})" if LABEL == "alpha-beta" else " (official)")
SOURCE_NAME = ("Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods for "
               f"{CORE_RELEASE}, from {URL}, retrieved {retrieved()}")


def text(cells, i):
    return cells[i][0] if i < len(cells) and cells[i] else ""


def colour(cells, i):
    return cells[i][1] if i < len(cells) and cells[i] else None


def first_bit_column(rows):
    """The column of bit 15 of the first word: the first header cell '15'."""
    for cells in rows:
        for i, c in enumerate(cells):
            if c and c[0] == "15":
                return i
    raise SystemExit("no bit header in a sheet")


def word(cells, start):
    """16 columns from start as a compact string, bit 15 first. 0/1 and
    one-letter bit names (A, B, D, R ...) are single bits, grouped in
    nibbles; a longer name is a field over its own cell and the empty cells
    after it, written NAME(width); bits the sheet leaves empty are '-'."""
    def cell(i):
        c = cells[start + i] if start + i < len(cells) else None
        return c[0] if c else ""
    toks, bits, pos = [], "", 0
    def flush():
        nonlocal bits
        if bits:
            toks.append(bits)
            bits = ""
    while pos < 16:
        t = cell(pos)
        if len(t) == 1:
            bits += t
            pos += 1
            if pos % 4 == 0:
                flush()
            continue
        if not t:
            bits += "-"
            pos += 1
            if pos % 4 == 0:
                flush()
            continue
        width = 1
        while pos + width < 16 and not cell(pos + width):
            width += 1
        flush()
        toks.append(f"{t}({width})")
        pos += width
    flush()
    return " ".join(toks).strip()


def has_content(cells, start, n=16):
    return any(cells[i] and cells[i][0] for i in range(start, min(start + n, len(cells))))


def trailing(cells, start):
    return " ".join(c[0] for c in cells[start:] if c and c[0] and c[0] not in
                    [str(i) for i in range(16)])


def wide_column(rows, namecol):
    """The AMMX sheet's "128" column (left of "1st p"), or None."""
    for cells in rows[:HEADER_ROWS]:
        if text(cells, namecol - 3) == "128":
            return namecol - 3
    return None


PIPE1 = re.compile(r"1st( ?p(ipe)?)?$")
PIPE2 = re.compile(r"2nd( ?p(ipe)?)?$")
BIT128 = re.compile(r"128 ?bit$")


def header_column(rows, namecol, pattern):
    """The column left of the names whose header matches pattern, or None."""
    for cells in rows[:HEADER_ROWS]:
        for i in range(namecol):
            if pattern.match(text(cells, i)):
                return i
    return None


def status_2026_12_20(*colours):
    """What the first colour that is set says about an instruction, by the
    legend of 2026-12-20."""
    c = next((c for c in colours if c and c != "#ffffff"), None)
    if c is None:
        return "not stated"
    if grey(c):
        return "planned"
    if green(c):
        return "drawbacks" if green(c) == "light" else "yes"
    r, g, b = rgb(c)
    if b > r and b > g:
        return "yes"            # blue: new 128-bit form
    if red(c):
        return "never use" if max(g, b) < 0x40 else "64-bit"
    return f"not stated ({c})"


def entries(rows, pipe_columns):
    """Rows of one sheet: name, first word, extension word(s), status, pipe,
    and for a sheet with a "128" column the 128-bit state."""
    b0 = first_bit_column(rows)
    namecol = b0 - 1
    wcol = wide_column(rows, namecol)
    pipe1, pipe2col = (header_column(rows, namecol, p) for p in (PIPE1, PIPE2))
    if pipe_columns and (pipe1 is None or pipe2col is None):
        raise SystemExit("no '1st p' or '2nd pipe' header in a sheet that needs them")
    col128 = header_column(rows, namecol, BIT128)
    out = []
    for cells in rows:
        name = text(cells, namecol)
        if not name or name in ("DECODER",) or name.isdigit() or CORE_HEADER.search(name):
            continue
        if not has_content(cells, b0):
            continue
        w1 = word(cells, b0)
        ext = word(cells, b0 + 17) if has_content(cells, b0 + 17) else ""
        # A third word (TEX, REX) has its bits in columns of their own: keep
        # them all, also the fixed 0 and 1 bits.
        if text(cells, b0 + 34) in ("0", "1"):
            more, note = trailing(cells, b0 + 50), ""
            ext += " + " + word(cells, b0 + 34)
        else:
            more, note = trailing(cells, b0 + 33), ""
        if NEW_LEGEND and more in ('"', "\u201c", "\u201d"):      # "ditto"
            more = out[-1]["note"] if out else ""
        if NEW_LEGEND and " " in more:      # a remark, not an extension word
            more, note = "", more
        planned = pipe_columns and grey(colour(cells, pipe1))
        status = "planned" if planned else "yes"
        if pipe_columns and NEW_LEGEND:
            status = status_2026_12_20(colour(cells, col128) if col128 is not None else None,
                                       colour(cells, pipe1))
            planned = status == "planned"
        pipe2 = pipe_columns and colour(cells, pipe2col) in GREEN
        marked = colour(cells, namecol) not in (None, "#ffffff")
        wide = None
        if wcol is not None and name != "FREE":
            g = green(colour(cells, pipe1))
            wide = ("yes" if red(colour(cells, wcol)) else
                    "discontinued" if g == "light" else
                    "coming" if g == "dark" else "")
        out.append(dict(name=name, w1=w1, ext=ext, more=more, planned=planned,
                        pipe2=pipe2, marked=marked, wide=wide,
                        status=status, note=note,
                        line=w1.replace(" ", "")[:4]))
    return out


# The legend of 2026-12-20 applies to every sheet whose AMMX sheet has no
# "128" column of its own (the legend of 2026-12-17).
_ammx = SHEETS[tab(SHEETS, "AMMX")]
NEW_LEGEND = wide_column(_ammx, first_bit_column(_ammx) - 1) is None


# ------------------------------------------------------------ output

def md(s):
    return s.replace("|", "\\|")


def frontmatter(title, tags, related, wide=False):
    lines = ["---", f'title: "{title}"', "type: reference", f"owner: {OWNER}",
             "status: draft", "origin: official", "basis: [core-developer]",
             "components: [cpu-68080]", "applies_to:", f"  core: {LABEL}",
             "  os: [any]", f'confirmed_on: "{CONFIRMED}"', f"tags: [{', '.join(tags)}]"]
    if related:
        lines.append("related:")
        lines += [f"  - {r}" for r in related]
    lines += ["sources:", f'  - "{SOURCE_NAME}"', f'  - "{STATUS_LEGEND_SRC if NEW_LEGEND else LEGEND_SRC}"']
    if wide:
        lines.append(f'  - "{AMMX_LEGEND_SRC}"')
    lines += [
              f"generated_from: {SOURCE}", "---", "",
              f"<!-- GENERATED by tools/intake/cpudecoder.py from {SOURCE}. Do not edit: "
              "change the original or this script, and regenerate. -->", ""]
    return lines


def tidy(lines):
    out = []
    for ln in lines:
        if ln == "" and out and out[-1] == "":
            continue
        out.append(ln.rstrip())
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def table(rows, pipe_columns):
    head = ["Instruction", "First word (bits 15..0)", "Extension word(s)"]
    wide = any(e["wide"] is not None for e in rows)
    if pipe_columns:
        head += ["In this core", "2nd/3rd pipe"]
    if wide:
        head += ["128-bit"]
    notes = any(e["note"] for e in rows)
    if notes:
        head += ["Remark in the sheet"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for e in rows:
        ext = e["ext"] + (f" + {e['more']}" if e["more"] else "")
        name = md(e["name"]) + (" (marked)" if e["marked"] else "")
        cols = [name, f"`{md(e['w1'])}`", f"`{md(ext)}`" if ext else ""]
        if pipe_columns:
            cols += [e["status"], "yes" if e["pipe2"] else ""]
        if wide:
            cols += [e["wide"] or ""]
        if notes:
            cols += [md(e["note"])]
        lines.append("| " + " | ".join(cols) + " |")
    return lines


READING = [
    "### Reading the tables",
    "",
    "- **Read first:** [../decoder-reading-rules.md](../decoder-reading-rules.md) "
    "holds the core developer's rules that the sheet does not show (for example: "
    "128-bit AMMX = word 2 bit 6 set, although the sheet shows 0; the 5th "
    "register bit by field position), the current colour legend and the known "
    "errors in the sheet.",
    "- Bits are written from bit 15 to bit 0, in groups of four; `0`, `1` "
    "and one-letter names (`A`, `B`, `D`, `R` ...) are single bits. A longer "
    "name is a field of the given width: `EA(6)` is the 6-bit effective "
    "address (mode and register), `REG(3)` a register number, `cc(4)` a "
    "condition. `-` marks a bit the sheet leaves empty. The widths follow the "
    "sheet's layout (a name in one cell, then empty cells).",
    "- **In this core:** `yes` = implemented in " + CORE_RELEASE + "; "
    "`planned` = grey in the sheet: planned, not yet implemented (Gunnar).",
    "- **2nd/3rd pipe:** `yes` = green in the sheet: the instruction can also "
    "issue in the second pipe, and on cores with three pipes in the second "
    "and third (Gunnar). Empty: first pipe only.",
    "- `(marked)`: the name cell has a background colour in the sheet whose "
    "meaning the sheet does not state.",
]

STATUS_LEGEND = [
    ("yes", "green (supported), or blue: a new 128-bit form, use it, it needs more testing"),
    ("drawbacks", "light green: available, with drawbacks"),
    ("planned", "grey: not active in this core, maybe planned"),
    ("64-bit", "rose: 64-bit AMMX, don't use it, it will be removed"),
    ("never use", "red: never use it"),
    ("not stated", "no colour, or one the legend does not have: ask before you use it"),
]
if NEW_LEGEND:
    i = next(i for i, ln in enumerate(READING) if ln.startswith("- **In this core:**"))
    READING[i] = (f"- **In this core** ({CORE_RELEASE}), from the sheet's colours (Gunnar, "
                  "2026-12-20): " + "; ".join(f"`{k}` = {v}" for k, v in STATUS_LEGEND) + ".")

AMMX_READING = [
    "- **128-bit** (AMMX only; Gunnar, 2026-12-17): `yes` = red in the "
    "sheet's \"128\" column: the new 128-bit form, use these. `coming` = "
    "dark green in the \"1st p\" column: becomes 128-bit (red) in a coming "
    "update. `discontinued` = light green in the \"1st p\" column: will be "
    "dropped from the instruction set; don't use it in new code.",
]

INT_GROUPS = [
    ("int-0.md", "line 0: immediates, bit operations, MOVEP, CAS, the 68080 moves", "0"),
    ("int-1-3.md", "lines 1-3: MOVE and MOVEA", "123"),
    ("int-4.md", "line 4: miscellaneous", "4"),
    ("int-5-7.md", "lines 5-7: ADDQ/SUBQ, Scc, DBcc, Bcc, MOVEQ, BANK", "567"),
    ("int-8-d.md", "lines 8-D: OR, SUB, line A, CMP/EOR, AND/MUL, ADD", "89abcd"),
    ("int-e-f.md", "lines E-F: shifts, bit fields, MOVE16, caches, LPSTOP", "ef"),
]


def line_of(e):
    b = e["line"]
    return format(int(b, 2), "x") if re.fullmatch(r"[01]{4}", b) else "?"


def doc(name, title, tags, summary, details, related=(), wide=False, dos=()):
    rel = ([] if name == "index.md" else [f"{OUTDIR}/index.md"]) + list(related)
    lines = frontmatter(title, tags, rel, wide)
    lines += ["## Summary", "", summary, "", "## Details", ""] + details
    lines += ["", "## Differences from AmigaOS / AROS / 68060", "",
              "Every instruction here is decoded by the 68080 core; the forms "
              "that the 68000-68060 do not have (68080 moves, B registers, "
              "AMMX, the second FPU path) fault on those CPUs.",
              "", "## Do / Don't", "",
              f"- DO check the core: `planned` forms do not exist in {CORE_RELEASE}, "
              "and a form that is not listed does not exist.",
              "- DO use the 2nd/3rd pipe column when ordering hot code: two "
              "pipe-1-only instructions in a row cannot pair.", *dos,
              "- DON'T take encodings from here without the instruction's "
              "description: the sheet gives encodings, not semantics (see "
              "[../prm/index.md](../prm/index.md))."]
    return name, tidy(lines)


def build():
    sh = SHEETS
    ints = entries(sh[tab(sh, "INT")], True)
    ammx = entries(sh[tab(sh, "AMMX")], True)
    dnow = entries(sh[DNOW], True)
    fpu_rows = sh[tab(sh, "FPU")]
    fpu_columns = header_column(fpu_rows, first_bit_column(fpu_rows) - 1, PIPE1) is not None
    fpu = entries(fpu_rows, fpu_columns)
    files = {}
    for fname, title, lines in INT_GROUPS:
        rows = [e for e in ints if line_of(e) in lines]
        n, t = doc(fname, f"68080 decoder map, integer {title}",
                   ["68080", "decoder", "opcodes", "pipes", "integer"],
                   f"The integer opcodes of {title}, as decoded by {CORE_RELEASE}: "
                   "the encoding of each form, whether it is implemented in this "
                   "core, and whether it can issue in the second (and third) pipe.",
                   READING + ["", f"### Opcodes ({len(rows)} forms)", ""] + table(rows, True))
        files[n] = t
    for fname, title, rows, pc, extra in [
            ("ammx.md", "AMMX", ammx, True,
             "AMMX instructions issue only in the first pipe."),
            ("3dnow.md", f"{DNOW} (FPU operations in the AMMX encoding)", dnow, True,
             f"The sheet names these \"{DNOW}\": FPU operations with three operands "
             "(source, B, destination) in the AMMX encoding space; the sheet "
             "gives no semantics (packed or scalar)."),
            ("fpu.md", "FPU (line F, coprocessor 1)", fpu, fpu_columns,
             "The old FPU instructions; new code uses the forms in "
             "[3dnow.md](3dnow.md) (Gunnar, 2026-12-26)." if fpu_columns else
             "The FPU sheet has no pipe or availability columns; FPU "
             "instructions issue only in the first pipe.")]:
        wide = any(e["wide"] is not None for e in rows)
        n, t = doc(fname, f"68080 decoder map, {title}",
                   ["68080", "decoder", "opcodes", fname.split(".")[0]]
                   + (["128-bit"] if wide else []),
                   f"The {title} opcodes as decoded by {CORE_RELEASE}. {extra}",
                   READING + (AMMX_READING if wide else [])
                   + ["", f"### Opcodes ({len(rows)} forms)", ""] + table(rows, pc),
                   wide=wide,
                   dos=(["- DO use the 128-bit forms (`yes` in the 128-bit column) in "
                         "new AMMX code.",
                         "- DON'T use `discontinued` forms in new code: they will be "
                         "dropped from the instruction set."] if wide else []))
        files[n] = t
    planned = [e["name"] for e in ints + ammx + dnow if e["planned"]]
    wide = {k: [e["name"] for e in ammx if e["wide"] == k]
            for k in ("yes", "coming", "discontinued")}
    has_wide = any(e["wide"] is not None for e in ammx)
    pipe2 = [e["name"] for e in ints + ammx + dnow if e["pipe2"]]
    files["index.md"] = doc("index.md", "68080 decoder map (Gunnar's decoder sheet)",
        ["68080", "decoder", "opcodes", "pipes", "index"],
        f"Every opcode form that {CORE_RELEASE} decodes, from the core developer's "
        "decoder sheet: integer, AMMX, the FPU operations in the AMMX space "
        f"(\"{DNOW}\") and the FPU. For each form: the encoding, whether it is "
        "implemented in that core or only planned, and whether it can issue in the "
        "second (and third) pipe.",
        ["### About the original", "",
         "- **Read first:** [../decoder-reading-rules.md](../decoder-reading-rules.md): "
         "the rules that go with the sheet, the current colour legend and the "
         "known errors. Check it with every new sheet release.",
         f"- Original: `{SOURCE}`, Gunnar's decoder sheet. It is leading; these "
         "files are generated from it by `tools/intake/cpudecoder.py`.",
         f"- Each release of the sheet belongs to one core release; "
         f"this one to {CORE_RELEASE} (taken from the {CORE_FROM}). A new release "
         "replaces the file, and the files are regenerated (Gunnar, 2026-12-02). "
         "Newer releases name their core in a header, which the converter reads "
         "(WDrijver, 2026-12-05).",
         "- The sheet gives encodings and the two colour marks, no descriptions "
         "or cycle counts. What the new instructions do: "
         "[../prm/index.md](../prm/index.md).",
         *([] if fpu_columns else [
         "- The FPU sheet has one green cell, at FMOVECR, outside any column with "
         "a stated meaning; it is not used here."]),
         *(["", "### Legend (Gunnar, 2026-12-20)", "",
            "The colour of the \"1st p\" column, and what the files say for it:", "",
            *(f"- `{k}`: {v}." for k, v in STATUS_LEGEND)] if NEW_LEGEND else
           ["", "### Legend (Gunnar, 2026-12-02)", "",
         "- Grey background in the \"1st p\" column: planned, not yet "
         "implemented in this development core. Otherwise implemented."]),
         "- Green background in the \"2nd pipe\" column: can also issue in the "
         "second pipe; on cores with three pipes, in the second and third.",
         ""] + (["### AMMX legend (Gunnar, 2026-12-17)", "",
                 "The AMMX sheet has a \"128\" column left of \"1st p\". In the "
                 "AMMX sheet only:", "",
                 "- Red in the \"128\" column: the new 128-bit form; use these.",
                 "- Dark green in the \"1st p\" column (and not red): becomes "
                 "128-bit (red) in a coming update.",
                 "- Light green in the \"1st p\" column: discontinued; it will be "
                 "dropped from the instruction set.",
                 ""] if has_wide else []) + ["### Files", "",
         "| Part | File |", "|---|---|"]
        + [f"| Integer, {title} | [{f}]({f}) |" for f, title, _ in INT_GROUPS]
        + ["| AMMX | [ammx.md](ammx.md) |",
           f"| FPU operations in the AMMX space ({DNOW}) | [3dnow.md](3dnow.md) |",
           "| FPU | [fpu.md](fpu.md) |",
           "", "### Counts", "",
           f"- Integer forms: {len(ints)}; AMMX: {len(ammx)}; {DNOW}: {len(dnow)}; "
           f"FPU: {len(fpu)}.",
           f"- Planned, not yet implemented ({len(planned)}): "
           + (", ".join(md(p) for p in planned) or "none") + ".",
           *([f"- AMMX 128-bit ({len(wide['yes'])}): "
              + (", ".join(md(p) for p in wide["yes"]) or "none") + ".",
              f"- AMMX becoming 128-bit: {len(wide['coming'])} forms; see "
              "[ammx.md](ammx.md).",
              f"- AMMX discontinued ({len(wide['discontinued'])}): "
              + (", ".join(md(p) for p in wide["discontinued"]) or "none") + "."]
             if has_wide else []),
           f"- Forms that can issue in the second (and third) pipe: {len(pipe2)}, "
           "all integer; see the integer files. AMMX and FPU instructions issue "
           "only in the first pipe."], wide=has_wide)[1]
    return files


# ------------------------------------------------------------ status, check

STATUS_RE = re.compile(r"^(status|last_verified):.*\n", re.M)


def body(text):
    return text.split("\n---\n", 1)[-1]


def keep_status(old, new):
    """Keep the status a maintainer gave a file while its body is unchanged."""
    if old is None or body(old) != body(new):
        return new
    fields = "".join(m.group(0) for m in STATUS_RE.finditer(old))
    return STATUS_RE.sub("", new, count=1).replace(
        "origin: ", fields + "origin: ", 1) if fields else new


def main():
    if "--core" in sys.argv:            # for tools/watch/gunnar_docs.py
        print(f"{CONFIRMED.split()[1]} {CORE_FROM}")
        return
    files = build()
    out = os.path.join(ROOT, OUTDIR)
    existing = set(os.listdir(out)) if os.path.isdir(out) else set()
    stale = []
    for rel, text_ in files.items():
        p = os.path.join(out, rel)
        old = open(p, encoding="utf-8").read() if os.path.isfile(p) else None
        files[rel] = text_ = keep_status(old, text_)
        if old != text_:
            stale.append(rel)
    extra = sorted(existing - set(files))
    if "--check" in sys.argv:
        if stale or extra:
            for s in stale + extra:
                print(f"out of date: {OUTDIR}/{s}", file=sys.stderr)
            sys.exit(1)
        print("OK")
        return
    os.makedirs(out, exist_ok=True)
    for rel in stale:
        with open(os.path.join(out, rel), "w", encoding="utf-8") as f:
            f.write(files[rel])
    for rel in extra:
        print(f"not generated any more, remove by hand: {OUTDIR}/{rel}")
    print(f"Wrote {len(stale)} of {len(files)} file(s) in {OUTDIR}/")


if __name__ == "__main__":
    main()
