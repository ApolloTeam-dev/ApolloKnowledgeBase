"""The AMMX pages of core/cpu-68080/prm/ammx/, used by prm68080.py.

The manual (AC68080PRM.odt) describes the 64-bit AMMX that the current core no
longer has, so its AMMX pages can't be converted as they are. These pages
are built from three sources instead, in this order of rank:

1. encodings, names and availability: the core developer's decoder sheet, read
   from core/cpu-68080/decoder/ammx.md (cpudecoder.py makes that file, so run
   it first). An opcode is never typed here;
2. what an instruction does: the core developer's answers, and the hardware
   test tools/v4/tests/ammx-128bit;
3. the manual, for names and descriptions that the first two confirm.

When a new sheet drops an instruction, or marks it planned, it disappears from
its page, and a page without instructions disappears. An instruction of the
sheet that no page describes stops the converter: add it to PAGES.
The examples are calculated by the models below, which are the same as those
of the hardware test."""
import os
import re

from covered_core import CORE, LABEL, ROOT, TESTED

SHEET = "core/cpu-68080/decoder/ammx.md"
SHEET_ODS = "sources/official/cpu-decoder/decoder_cpu.ods"
TEST = "tools/v4/tests/ammx-128bit"
OUT = "core/cpu-68080/prm"
MEASURED = TESTED["ammx"]       # the core the test last passed on

SOURCES = [
    f"Gunnar (core developer), 68080 decoder sheet decoder_cpu.ods ({SHEET})",
    "Gunnar (core developer), answers on the 128-bit form, register numbers, "
    "VLOADM/VSTOREM and VLSR1/VLSL1, 2026-12-18 and 2026-12-25 (relayed by WDrijver)",
    f"Hardware test {TEST} on a V4 UniCorn",
    "Apollo 68080 Programmer's Reference Manual, AC68080PRM.odt (AMMX pages)",
]


# ------------------------------------------------------- the decoder sheet

def sheet_rows():
    """{short name: (name in the sheet, word 1, word 2)} of the instructions
    that the current core has."""
    rows = {}
    with open(os.path.join(ROOT, SHEET), encoding="utf-8") as f:
        for ln in f:
            m = re.match(r"^\| ([^|]+) \| `(1111 111[^`]+)` \| `([^`]+)` \| (\w+) \|", ln)
            if m and m.group(4) in ("yes", "drawbacks"):
                # word 3 (TEX, REX) is in TEX_BODY; the tables show word 2
                rows[m.group(1).split()[0].upper()] = (
                    m.group(1), m.group(2), m.group(3).split(" + ")[0])
    return rows


ROWS = sheet_rows()


def opcode(key):
    """The low byte of word 2 as the core wants it: bit 6 set, except for TEX and
    REX, which are no vector instructions."""
    low = int("".join(ROWS[key][2].split()[-2:]), 2)
    return low if key in ("TEX", "REX") else low | 0x40


def word2_high(key, b, d):
    """Bits 15-8 of word 2: a constant from the sheet, or the register field."""
    f = ROWS[key][2].split()
    hi = int(f[0], 2) if re.fullmatch("[01]{4}", f[0]) else b & 15
    return hi << 12 | (d & 15) << 8


def words(key, ea, b=0, d=0):
    """The two words. ea is the 6-bit EA; an EA register above V15 is given as
    64 + EA (word 1 bit 8)."""
    w1 = 0xFE00 | (ea >> 6) << 8 | (b >> 4) << 7 | (d >> 4) << 6 | (ea & 63)
    return w1, word2_high(key, b, d) | opcode(key)


def dcw(key, text, ea, b=0, d=0):
    w = words(key, ea, b, d)
    return f"    dc.w    ${w[0]:04X},${w[1]:04X}      ; {text}"


# ------------------------------------------------------------- the models

A = bytes.fromhex("0102030405060708F0E0D0C0FF807F00")
B = bytes.fromhex("10203040506070800102030410FF8001")
D = bytes.fromhex("AAAAAAAAAAAAAAAA5555555555555555")


A128 = bytes.fromhex("8000000000000001800000000000000F")


def by(f, a=A, b=B):
    return bytes(f(x, y) & 255 for x, y in zip(a, b))


def wo(f, a=A, b=B, signed=False):
    out = b""
    for i in range(0, 16, 2):
        x, y = (int.from_bytes(v[i:i + 2], "big", signed=signed) for v in (a, b))
        out += (f(x, y) & 0xFFFF).to_bytes(2, "big")
    return out


def c2p(a):
    out = bytearray(16)
    for i in range(128):
        if a[i & 15] >> (7 - (i >> 4)) & 1:
            out[i >> 3] |= 0x80 >> (i & 7)
    return bytes(out)


def shift(a, left):
    v = int.from_bytes(a, "big")
    return (v << 1 & (1 << 128) - 1 if left else v >> 1).to_bytes(16, "big")


def merge(n, a=A, b=B):
    return b"".join(b[i:i + n] + a[i:i + n] for i in range(0, 16, n))


def vmula(a, b):
    out = bytearray(16)
    for i in range(16):
        if i & 3:
            al = a[i & ~3]
            out[i] = b[i] if al == 255 else min(255, a[i] + (al * b[i] >> 8))
    return bytes(out)


def packpix(b, d):
    out = b""
    for q in (d[:8], b[:8], d[8:], b[8:]):
        for i in (0, 4):
            out += ((q[i + 1] & 0xF8) << 8 | (q[i + 2] & 0xFC) << 3 | q[i + 3] >> 3
                    ).to_bytes(2, "big")
    return out


def unpackpix(a):
    out = b""
    for k in (0, 1, 4, 5, 2, 3, 6, 7):
        c = int.from_bytes(a[2 * k:2 * k + 2], "big")
        r, g, b = c >> 11, c >> 5 & 63, c & 31
        out += bytes([0, r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2])
    return out


def packuswb(b, d):
    out = b""
    for v in (d, b):
        for i in range(0, 16, 2):
            x = int.from_bytes(v[i:i + 2], "big", signed=True)
            out += bytes([max(0, min(255, x))])
    return out


def hx(v):
    s = " ".join(f"{x:02X}" for x in v[:16])
    return s[:23] + "  " + s[24:]


def example(rows):
    n = max(len(r[0]) for r in rows)
    return ["```text"] + [f"{r[0]:<{n}}  {hx(r[1])}" for r in rows] + ["```", ""]


# -------------------------------------------------------------- the pages

class Page:
    """keys: the instructions (short names of the sheet). table: rows
    (key, operands, operation). body: lines, after the tables. asm: example
    lines (key, text, ea, b, d). sheet_only: nothing but the sheet describes these
    instructions yet, no test ran: the page claims no more than that."""

    def __init__(self, slug, title, summary, table, asm, body, dos, tags=(),
                 sheet_only=False):
        self.sheet_only = sheet_only
        self.slug, self.title, self.summary = slug, title, summary
        self.table = [r for r in table if r[0] in ROWS]
        self.asm = [r for r in asm if r[0] in ROWS]
        self.body, self.dos, self.tags = body, dos, list(tags)
        self.keys = [r[0] for r in table]


V3 = "`(ea),b,d`"
REGS = (2, 3, 4)            # the examples use v2,v3,v4


def rrr(key):
    return (key, f"{key.lower()} v2,v3,v4", *REGS)


def sat(hi):
    return lambda x, y: min(hi, x + y)


TEX_BODY = [
    "- X and Y are 16.16 fixed-point numbers in address registers. Only the upper "
    "16 bits, the integer part, count.",
    "- Dm is the width of a line in bytes, any size.",
    "- These are not vector instructions: word 2 bit 6 stays 0, and only one byte "
    "moves.",
    "",
    "Word 1 is `1111 1110 BD11 0` + An, with B and D the 5th bits of Dm and Dn. "
    "Word 2 is Dm (bits 15-12), Dn (bits 11-8) and the opcode. Word 3 names the "
    "two address registers:",
    "",
    "| Word 3 bits | Content |", "|---|---|",
    "| 15 | `0` |", "| 14-12 | Ay |", "| 11-4 | empty in the sheet: write 0 |",
    "| 3 | `0` |", "| 2-0 | Ax |",
    "",
    "```asm",
    "    dc.w    $FE32,$013E,$4003   ; tex (a2,a3,a4*d0),d1",
    "    dc.w    $FE32,$013F,$4003   ; rex d1,(a2,a3,a4*d0)",
    "```", "",
    "With d0 = 16, a3 = $00038000 (X 3.5) and a4 = $00024000 (Y 2.25), both use "
    "the byte at a2 + 3 + 2 x 16 = a2 + 35.",
    "",
    "This is EA mode 110. Until 2026-12-28 the sheet had mode 101 (`$FE2A` in "
    "these examples), and the core of that time accepted both. Use 110.",
    "",
    "Bits 15 and 3 of word 3 must be 0, as in the sheet. This page had them as 1 "
    "(`$C00B`) until 2026-12-31, and older cores need that form: they take Y from "
    "a data register when bit 15 is 0. Newer cores follow the sheet, and use the "
    "byte at An when both bits are 1. No form works on both (tested 2026-12-31).",
]


PAGES = [
    Page("vlogic", "VAND, VOR, VEOR, VANDN, VNOR: 128-bit logic",
         "Bitwise logic on all 128 bits of a V register.",
         [("VAND", V3, "d = (ea) AND b"),
          ("VOR", V3, "d = (ea) OR b"),
          ("VEOR", V3, "d = (ea) EOR b"),
          ("VANDN", V3, "d = NOT (ea) AND b: the first operand is inverted"),
          ("VNOR", V3, "d = NOT ((ea) OR b)")],
         [rrr("VAND"), ("VAND", "vand v18,v19,v20", 64 + 2, 19, 20), rrr("VNOR")],
         example([("(ea)", A), ("b", B), ("VAND", by(lambda x, y: x & y)),
                  ("VOR", by(lambda x, y: x | y)), ("VEOR", by(lambda x, y: x ^ y)),
                  ("VANDN", by(lambda x, y: ~x & y)),
                  ("VNOR", by(lambda x, y: ~(x | y)))])
         + ["VNOR with the same register twice inverts it: `vnor v2,v2,v4` is "
            "d = NOT v2."],
         ["- DO put the operand to invert first in VANDN; b is not inverted."],
         ["pand", "por", "peor", "pandn"]),
    Page("vadd", "VADD, VADDus: vector add",
         "Adds 16 bytes or 8 words, wrapping around or limited to the largest "
         "unsigned value.",
         [("VADD.B", V3, "16 bytes: d = (ea) + b, wraps around"),
          ("VADD.W", V3, "8 words: d = (ea) + b, wraps around"),
          ("VADDUS.B", V3, "16 unsigned bytes: d = min(255, (ea) + b)"),
          ("VADDUS.W", V3, "8 unsigned words: d = min(65535, (ea) + b)")],
         [rrr("VADD.B"), rrr("VADDUS.B"), rrr("VADDUS.W")],
         example([("(ea)", A), ("b", B), ("VADD.B", by(lambda x, y: x + y)),
                  ("VADD.W", wo(lambda x, y: x + y)), ("VADDus.B", by(sat(255))),
                  ("VADDus.W", wo(sat(65535)))]),
         ["- DO use the `us` forms for pixels and other values that must not wrap "
          "around."],
         ["padd", "saturation"]),
    Page("vsub", "VSUB, VSUBus: vector subtract",
         "Subtracts the first operand from b, for 16 bytes or 8 words, wrapping "
         "around or limited to 0.",
         [("VSUB.B", V3, "16 bytes: d = b - (ea), wraps around"),
          ("VSUB.W", V3, "8 words: d = b - (ea), wraps around"),
          ("VSUBUS.B", V3, "16 unsigned bytes: d = max(0, b - (ea))"),
          ("VSUBUS.W", V3, "8 unsigned words: d = max(0, b - (ea))")],
         [rrr("VSUB.B"), rrr("VSUBUS.B"), rrr("VSUBUS.W")],
         example([("(ea)", A), ("b", B), ("VSUB.B", by(lambda x, y: y - x)),
                  ("VSUB.W", wo(lambda x, y: y - x)),
                  ("VSUBus.B", by(lambda x, y: max(0, y - x))),
                  ("VSUBus.W", wo(lambda x, y: max(0, y - x)))]),
         ["- DON'T swap the operands: the first one is what gets subtracted, "
          "as with SUB."],
         ["psub", "saturation"]),
    Page("vavg", "VAVG.B: vector average",
         "Averages 16 unsigned byte pairs, rounded up.",
         [("VAVG.B", V3, "16 unsigned bytes: d = ((ea) + b + 1) >> 1")],
         [rrr("VAVG.B")],
         example([("(ea)", A), ("b", B),
                  ("VAVG.B", by(lambda x, y: x + y + 1 >> 1))]),
         ["- DO use it to mix two rows of bytes half and half; the sum does not "
          "overflow."],
         ["pavgb"]),
    Page("vmul", "VMUL88, VMULHW, VMULLW: vector multiply",
         "Multiplies 8 signed words and keeps 16 bits of each 32-bit product: the "
         "middle, high or low part.",
         [("VMUL88", V3, "8 signed words: d = bits 23-8 of (ea) x b"),
          ("VMULHW", V3, "8 signed words: d = bits 31-16 of (ea) x b"),
          ("VMULLW", V3, "8 signed words: d = bits 15-0 of (ea) x b")],
         [rrr("VMUL88"), rrr("VMULHW"), rrr("VMULLW")],
         example([("(ea)", A), ("b", B),
                  ("VMUL88", wo(lambda x, y: x * y >> 8, signed=True)),
                  ("VMULHW", wo(lambda x, y: x * y >> 16, signed=True)),
                  ("VMULLW", wo(lambda x, y: x * y, signed=True))])
         + ["VMUL88 multiplies 8.8 fixed-point numbers. The core has no vector "
            "shift by more than 1 bit ([vshift.md](vshift.md)). A multiply by a "
            "power of two shifts words left (VMULLW) or right (VMULHW, VMUL88)."],
         ["- DON'T use a word above $7FFF as an unsigned factor: the words are "
          "signed."],
         ["pmul", "pmulh", "pmull", "fixed-point"]),
    Page("vmula", "VMULA: alpha multiply and add for 32-bit pixels",
         "Fades four 32-bit pixels in b by the alpha of the first operand and "
         "adds the first operand's colours.",
         [("VMULA", V3, "4 pixels, each colour byte: d = (ea) + ((alpha x b) >> 8), "
           "at most 255")],
         [rrr("VMULA")],
         ["- alpha is the top byte of each pixel in (ea). The byte order of a pixel "
          "is alpha, red, green, blue.",
          "- alpha = 255: d = b, nothing is added.",
          "- The alpha byte of d is always 0.", ""]
         + (lambda a, b: example([("(ea)", a), ("b", b), ("VMULA", vmula(a, b))]))(
             bytes.fromhex("401062DC0010203080FFFFFFFF123456"),
             bytes.fromhex("00FF80B000405060004080FF00778899")),
         ["- DO put the sprite with its alpha in (ea) and the background in b.",
          "- DON'T read an alpha value from the result: it is 0."],
         ["pmula", "alpha", "blending"]),
    Page("vshift", "VLSR1, VLSL1: vector shift by 1 bit",
         "Shifts the 128-bit operand by 1 bit, right or left.",
         [("VLSR1", "`(ea),d`", "d = (ea) >> 1, 0 into bit 127"),
          ("VLSL1", "`(ea),d`", "d = (ea) << 1, 0 into bit 0")],
         [("VLSR1", "vlsr1 v2,v4", 2, 0, 4), ("VLSL1", "vlsl1 v2,v4", 2, 0, 4)],
         ["- The count is fixed: word 2 bits 15-12 are always `0001` (G, "
          "2026-12-25).",
          "- The operand is one 128-bit value: the bit that leaves one 64-bit half "
          "enters the other half.", ""]
         + example([("(ea)", A128), ("VLSR1", shift(A128, 0)),
                    ("VLSL1", shift(A128, 1))]),
         ["- DON'T look for a shift by a register or by more than 1 bit: this core "
          "has none. Shift words with a multiply ([vmul.md](vmul.md)).",
          "- DON'T use it to shift separate bytes, words or longs without clearing "
          "the bits that cross over: AND the result with a mask."],
         ["shift", "lsr", "lsl", "lslq", "lsrq"]),
    Page("bsel", "BSEL: bit select",
         "Takes each bit from the first operand where the mask in b is 1, and keeps "
         "the bit of d where it is 0.",
         [("BSEL", "`(ea),mask,d`", "d = ((ea) AND b) OR (d AND NOT b)")],
         [rrr("BSEL")],
         example([("(ea)", A), ("b (mask)", B), ("d before", D),
                  ("d after", bytes(x & m | o & ~m & 255 for x, m, o in zip(A, B, D)))]),
         ["- DO remember that d is an input too: load it before the instruction."],
         ["mask", "select"]),
    Page("c2p", "C2P, P2C: chunky to planar and back",
         "C2P turns 16 chunky pixels into 8 planar words; P2C does the reverse.",
         [("C2P", "`(ea),d`", "word n of d = bit 7-n of the 16 bytes of (ea)"),
          ("P2C", "`(ea),d`", "bit 7-n of the 16 bytes of d = word n of (ea)")],
         [("C2P", "c2p v2,v4", 2, 0, 4), ("P2C", "p2c v2,v4", 2, 0, 4)],
         ["- C2P: the first word of d holds bit 7 of every pixel, the last word "
          "bit 0. Bitplane 0 of an Amiga screen is the last word.",
          "- The first pixel is bit 15 of each word.",
          "- Set the b field to 0.", ""]
         + (lambda a: example([("(ea)", a), ("C2P", c2p(a))]))(
             bytes.fromhex("FE000000000000070102030400000080")),
         ["- DON'T use it as two 8-pixel conversions: the 16 pixels are converted as "
          "one block, a word per plane."],
         ["chunky", "planar"]),
    Page("merge", "MERGEB, MERGEW, MERGEL: interleave two vectors",
         "Interleaves the bytes, words or longs of two vectors into a pair of "
         "registers.",
         [("MERGEB", "`(ea),b,d:d+1`", "d:d+1 = b0, a0, b1, a1, ... (bytes)"),
          ("MERGEW", "`(ea),b,d:d+1`", "d:d+1 = b0, a0, b1, a1, ... (words)"),
          ("MERGEL", "`(ea),b,d:d+1`", "d:d+1 = b0, a0, b1, a1, ... (longs)")],
         [("MERGEB", "mergeb v2,v3,v4:v5", *REGS)],
         ["Here a is the first operand, and b0 and a0 are the elements at the lowest "
          "address. The element of b comes first. Each instruction writes two "
          "registers: d gets the first 16 bytes, d+1 the next 16.", ""]
         + example([("(ea)", A), ("b", B)]
                   + [(f"{n} d", merge(k)) for n, k in
                      (("MERGEB", 1), ("MERGEW", 2), ("MERGEL", 4))]
                   + [(f"{n} d+1", merge(k)[16:]) for n, k in
                      (("MERGEB", 1), ("MERGEW", 2), ("MERGEL", 4))]),
         ["- DO keep two registers free for the result.",
          "- DO use MERGEB with a zero register in b to widen unsigned bytes to "
          "words."],
         ["interleave", "transpose"]),
    Page("packpix", "PACKPIX, UNPACKPIX: 32-bit and 16-bit pixels",
         "PACKPIX stores eight 32-bit pixels as RGB565; UNPACKPIX expands eight "
         "RGB565 pixels to 32 bits.",
         [("PACKPIX", "`b,d,(ea)`", "8 pixels of b and d to 8 RGB565 words at (ea)"),
          ("UNPACKPIX", "`(ea),d:d+1`", "8 RGB565 words of (ea) to 8 pixels in d:d+1")],
         [("PACKPIX", "packpix v3,v4,(a2)", 0x12, 3, 4),
          ("UNPACKPIX", "unpackpix v2,v4:v5", 2, 0, 4)],
         ["The order of the pixels is not the order of the registers. The core's "
          "order is the definition (WDrijver, 2026-12-25). In groups of two pixels:",
          "",
          "- PACKPIX writes: high half of d, high half of b, low half of d, low "
          "half of b.",
          "- UNPACKPIX: d gets the pixel groups 1 and 3 of (ea), d+1 the groups 2 "
          "and 4. The alpha byte is 0, and the top bits of a colour fill its low "
          "bits, so $1F becomes $FF. Set its b field to 0.", ""]
         + (lambda b, d: example([("b", b), ("d", d), ("PACKPIX", packpix(b, d))]))(
             bytes.fromhex("00FF00000000FF000000 00FF00FFFFFF".replace(" ", "")),
             bytes.fromhex("00FFFF0000FF00FF0000FFFF00808080"))
         + (lambda a: example([("(ea)", a), ("UNPACKPIX d", unpackpix(a)),
                               ("UNPACKPIX d+1", unpackpix(a)[16:])]))(
             bytes.fromhex("F80007E0001FFFFFFFE0F81F07FF8410")),
         ["- DO load the pixels in this order: for eight pixels in a row, d = "
          "pixels 1, 2, 5, 6 and b = pixels 3, 4, 7, 8.",
          "- DON'T use UNPACKPIX or PACKPIX for a 15-bit format: they are RGB565 "
          "only."],
         ["pack3216", "unpack1632", "rgb565", "argb", "pixel-format"]),
    Page("packuswb", "PACKUSWB, UNPACKBUSW: words to bytes and back",
         "PACKUSWB packs 16 signed words to unsigned bytes, limited to 0-255; "
         "UNPACKBUSW widens 16 unsigned bytes to words.",
         [("PACKUSWB", "`b,d,(ea)`", "16 bytes at (ea): the 8 words of d, then the 8 "
           "words of b, each limited to 0-255"),
          ("UNPACKBUSW", "`(ea),d:d+1`", "16 words in d:d+1: the 16 bytes of (ea), "
           "zero-extended")],
         [("PACKUSWB", "packuswb v3,v4,(a2)", 0x12, 3, 4),
          ("UNPACKBUSW", "unpackbusw v2,v4:v5", 2, 0, 4)],
         ["**The words of d come first**, although b is written first. Both "
          "instructions keep the natural order, so UNPACKBUSW to v4:v5 and PACKUSWB "
          "with b = v5 and d = v4 give the original bytes back. The destination of "
          "PACKUSWB can also be a V register.", ""]
         + (lambda b, d: example([("b", b), ("d", d), ("PACKUSWB", packuswb(b, d))]))(
             bytes.fromhex("0009000A000B000C000D000E7FFF8000"),
             bytes.fromhex("0001000200030004000500060100FFFF"))
         + example([("(ea)", A), ("UNPACKBUSW d", merge(1, A, bytes(16))),
                    ("UNPACKBUSW d+1", merge(1, A, bytes(16))[16:])]),
         ["- DO put the first 8 words in d and the next 8 in b.",
          "- DO use this pair for calculations that need more than 8 bits per byte: "
          "widen, calculate with words, pack."],
         ["saturation", "widen"]),
    Page("splat", "SPLATB, SPLATW, SPLATL: fill a vector with one value",
         "Repeats a byte, word or long from a data register or memory over a V "
         "register.",
         [("SPLATB", "`(ea),d`", "16 bytes: d = the byte of (ea), repeated"),
          ("SPLATW", "`(ea),d`", "8 words: d = the word of (ea), repeated"),
          ("SPLATL", "`(ea),d`", "4 longs: d = the long of (ea), repeated")],
         [("SPLATB", "splatb d1,v4", 1, 0, 4), ("SPLATW", "splatw d1,v4", 1, 0, 4),
          ("SPLATL", "splatl (a2),v4", 0x12, 0, 4)],
         ["- EA modes 000 and 001 are data registers here, not V registers: "
          "mode 000 is D0-D7, mode 001 is D8-D15.",
          "- A data register gives its lowest byte or word. A memory operand is one "
          "byte, word or long."],
         ["- DO load constants, colours and masks this way instead of from a "
          "16-byte table in memory."],
         ["fill", "constant"]),
    Page("storemask", "STOREMask: store bytes under a bit mask",
         "Stores the bytes of a V register whose bit in a data register is 1.",
         [("STOREMASK", "`b,mask,(ea)`", "byte n of (ea) = byte n of b where bit 15-n "
           "of the mask is 1; the other bytes stay as they are")],
         [("STOREMASK", "storemask v3,d1,(a2)", 0x12, 3, 1)],
         ["The mask is in bits 15-0 of a data register: bit 15 belongs to the first "
          "byte, bit 0 to the last one. **1 = write.** The mask register is in word 2 "
          "bits 11-8.", "",
          "```text", "mask       A53C = 1010 0101 0011 1100",
          "written    bytes 0, 2, 5, 7, 10, 11, 12, 13", "```", ""],
         ["- DO use it for the left and right edge of a row, and for text and "
          "sprites with a 1-bit mask.",
          "- DON'T take over code for the old STOREILM or STOREM: those used one mask "
          "byte per data byte."],
         ["mask", "storem2", "storeilm", "transparency"]),
    Page("vloadm", "VLOADM, VSTOREM: load and store V registers",
         "Moves 1 to 32 consecutive V registers from or to memory, 16 bytes each.",
         [("VLOADM", "`(ea),d-dn`", "Count + 1 registers from StartReg on = memory"),
          ("VSTOREM", "`b-bn,(ea)`", "memory = Count + 1 registers from StartReg on")],
         [("VLOADM", "vloadm (a0)+,v2-v5", 0x18, 2, 3),
          ("VSTOREM", "vstorem v2-v5,(a1)", 0x11, 2, 3),
          ("VLOADM", "vloadm (a0),v18-v21", 0x10, 18, 3),
          ("VSTOREM", "vstorem v0-v31,(a0)+", 0x18, 0, 31)],
         ["- StartReg is in word 2 bits 15-12, with its 5th bit in B. Count is in "
          "bits 11-8, with its 5th bit in D (G, 2026-12-25).",
          "- **Count is the number of registers minus 1**: 0 moves one register, 31 "
          "all of them.",
          "- The first register is at the lowest address. (An)+ moves the pointer by "
          "16 x (Count + 1).",
          "- With Count 0 this is the plain load or store of one register. The old "
          "LOAD and STORE do not exist any more."],
         ["- DO save and restore V registers with one VSTOREM and one VLOADM (G, "
          "2026-12-26).",
          "- DON'T put the number of registers in Count: subtract 1."],
         ["load", "store", "save", "restore"]),
    Page("datastm", "DATASTM, DATALDM: store and load data registers",
         "Moves 1 to 32 consecutive data registers to or from memory, 4 bytes each.",
         [("DATASTM", "`Dn-Dm,(ea)`", "memory = Count + 1 longs from StartReg on"),
          ("DATALDM", "`(ea),Dn-Dm`", "Count + 1 data registers from StartReg on = "
           "longs from memory")],
         [("DATASTM", "datastm d0-d3,(a2)+", 0x1A, 0, 3),
          ("DATALDM", "dataldm (a2)+,d8-d25", 0x1A, 8, 17)],
         ["- StartReg is in word 2 bits 15-12, with its 5th bit in B. Count is in "
          "bits 11-8, with its 5th bit in D.",
          "- **Count is the number of registers minus 1.** (An)+ moves the pointer by "
          "4 x (Count + 1).",
          "- Bit 6 of word 2 makes no difference here."],
         ["- DO save D0-D31 with one DATASTM and restore them with one DATALDM (G, "
          "2026-12-26). They need no BANK."],
         ["movem", "save", "restore", "data-registers"]),
    Page("addrstm", "ADDRSTM, ADDRLDM: store and load address registers",
         "Store or load a row of the address registers A0-A15, 32 bits each, with one "
         "instruction. They reach no other register, so not ACC0 or ACC1.",
         [("ADDRSTM", "`An-Am,(ea)`", "address registers to memory, 4 bytes each"),
          ("ADDRLDM", "`(ea),An-Am`", "memory to address registers, 4 bytes each")],
         [],
         ["- The sheet's only remark is \"works on addr register\".",
          "- StartReg is the number of the first register: 0-15 = A0-A15. Count is "
          "the number of registers minus 1, as in DATASTM ([datastm.md](datastm.md)).",
          "- They only do A0-A15 for now (TuKo, 2026-12-28). Tested on a V4 UniCorn "
          "with a newer test core, 2026-12-28, ADDRSTM only: StartReg 0 and Count 15 store A0-A15 in 64 bytes. With B = 1 "
          "or D = 1 the same registers come out again. A = 1 takes the address "
          "register of the EA from A8-A15. Bit 6 of word 2 makes no difference.",
          "- No form stores ACC0 or ACC1: every StartReg, with Count 0 and 1, all "
          "values of A, B and D, and both values of bit 6 were tried in that test. To "
          "save the accumulators see [mac.md](../integer/mac.md).",
          "- The short form for A8-A15 (TuKo, 2026-12-28) needs a recent core and "
          "is not tested here: "
          "`$FE18,$8780` saves A8-A15 to `(a0)+`, `$FE18,$8782` restores them from "
          "`(a0)+`. For older cores use LEA with MOVE.L.",
          "- **Not tested yet:** ADDRLDM."],
         ["- DO check the core number before you use the short form.",
          "- DON'T let an ADDRLDM row include A7 by accident: it is the stack "
          "pointer."],
         ["movem", "save", "restore", "address-registers"], sheet_only=True),
    Page("tex", "TEX, REX: read and write a byte of a texture",
         "TEX reads the byte at (X,Y) of an 8-bit texture; REX writes one.",
         [("TEX", "`(An,Ax,Ay*Dm),Dn`", "Dn = byte at An + X + Y x Dm"),
          ("REX", "`Dn,(An,Ax,Ay*Dm)`", "byte at An + X + Y x Dm = Dn")],
         [], TEX_BODY,
         ["- DO use TEX for 8-bit texture mapping with the CPU: rotozoomers and "
          "games such as Doom (G, [coding-guidelines.md]"
          "(../../coding-guidelines.md)).",
          "- DO keep X and Y inside the map yourself: there is no check and no "
          "wrap-around.",
          "- DO use maggie.library for 3D, truecolor, filtering or a Z-buffer (G).",
          "- DON'T use the older TEX8, TEX16 and TEX24 forms: the decoder sheet "
          "does not have them."],
         ["texture"]),
]


# ----------------------------------------------------------------- output

FORMAT_MD = """\
AMMX is a line-F coprocessor with id 7. It has 32 vector registers of its own,
V0-V31, each 128 bits (16 bytes) wide. Most instructions take three operands:
two sources and a destination.

### Encoding

| Word | Bits | Content |
|---|---|---|
| 1 | 15-9 | `1111111` |
| 1 | 8 | A: bit 4 of an EA register |
| 1 | 7 | B: bit 4 of the register in word 2 bits 15-12 |
| 1 | 6 | D: bit 4 of the register in word 2 bits 11-8 |
| 1 | 5-3 | EA mode |
| 1 | 2-0 | EA register |
| 2 | 15-12 | b |
| 2 | 11-8 | d |
| 2 | 7-0 | opcode, with bit 6 = 1 |

- **Bit 6 of word 2 is 1** in every vector instruction: that is the 128-bit
  form (G, 2026-12-18). The decoder sheet shows 0 there. The pages in this
  folder show the opcode as the core wants it.
- A register number is its 5th bit x 16 + the 4-bit field (G, 2026-12-18).
  The 5th bit goes with the position of the field, whatever the field is
  called (G, 2026-12-25).
- BANK is not used on AMMX instructions (G, 2026-12-26).

### The first operand, (ea)

| Operand | Mode | Register | A |
|---|---|---|---|
| V0-V7 | 000 | 0-7 | 0 |
| V8-V15 | 001 | 0-7 | 0 |
| V16-V23 | 000 | 0-7 | 1 |
| V24-V31 | 001 | 0-7 | 1 |
| (An) | 010 | An | 0 |
| (An)+ | 011 | An | 0 |
| -(An) | 100 | An | 0 |
| d16(An) | 101 | An | 0 |
| d8(An,Xn) | 110 | An | 0 |
| #imm | 111 | 4 | 0 |

- A memory operand is 16 bytes. (An)+ and -(An) move the pointer by 16.
- An immediate is 4 words (64 bits) after word 2, and both 64-bit halves use it.
  That was measured with 4 equal words only, so prefer SPLAT for constants.
- Checked by test: V registers, (An), (An)+ and #imm. The other modes are the
  manual's.
- SPLAT takes a data register or a smaller memory operand here, and the
  store instructions write to it: see their pages.

### Instructions

"""


def frontmatter(title, tags, related, sheet_only=False):
    out = ["---", f'title: "{title}"', "type: reference", "owner: WDrijver",
           "status: draft", "origin: official",
           *(["basis: [core-developer]"] if sheet_only else
             ["basis: [core-developer, measured, official]",
              f'measured_on: "{MEASURED}"']), "components: [cpu-68080]",
           "applies_to:", f"  core: {LABEL}", "  os: [any]",
           f'confirmed_on: "{CORE}"', f"tags: [{', '.join(tags)}]", "related:"]
    out += [f"  - {r}" for r in related]
    out += ["sources:"] + [f'  - "{s}"' for s in SOURCES[:1 if sheet_only else None]]
    out += [f"generated_from: {SHEET_ODS}", "---", "",
            "<!-- GENERATED by tools/intake/prm68080.py (ammxpages.py) from "
            f"{SHEET_ODS}. Do not edit: change ammxpages.py and regenerate. -->", ""]
    return out


def shown(key):
    """The sheet's name, with the size in upper case (VSUB.w is VSUB.W)."""
    return re.sub(r"\.[bwl]$", lambda m: m.group(0).upper(), ROWS[key][0].split()[0])


def show_word(w):
    """The sheet's word as fields; the low byte as the core wants it."""
    return w.replace("Reg-B(4)", "b(4)").replace("Reg-Dest(4)", "d(4)")


def render(p):
    fm = frontmatter(p.title, ["68080", "ammx"] + sorted(
        {k.split(".")[0].lower() for k, *_ in p.table} | set(p.tags)),
        [f"{OUT}/ammx/ammx-format.md", "core/cpu-68080/decoder-reading-rules.md"],
        p.sheet_only)
    out = fm + ["## Summary", "", p.summary, "", "## Details", "",
                "| Instruction | Operands | Result |", "|---|---|---|"]
    out += [f"| {shown(k)} | {o} | {op} |" for k, o, op in p.table]
    if not p.sheet_only:
        out += ["", "No condition codes change."]
    out += ["", "### Encoding", "",
            "| Instruction | Word 1 | Word 2 bits 15-8 | Word 2 bits 7-0 |",
            "|---|---|---|---|"]
    for k, *_ in p.table:
        hi = " ".join(show_word(ROWS[k][2]).split()[:-2])
        low = int("".join(ROWS[k][2].split()[-2:]), 2) if p.sheet_only else opcode(k)
        out.append(f"| {shown(k)} | `{ROWS[k][1]}` | `{hi}` | `${low:02X}` |")
    out += ["", "A, B and D are the 5th register bits: see "
            "[ammx-format.md](ammx-format.md).", "",
            "### Notes" if p.sheet_only else "### Example", ""]
    if p.asm:
        out += ["The assemblers don't know the current AMMX names and opcodes yet, "
                "so write the words:", "", "```asm"]
        out += [dcw(*r) for r in p.asm] + ["```", ""]
    out += p.body
    out += ["", "### Evidence", "", "| Claim | Source | Method |", "|---|---|---|",
            f"| Encoding, name and availability | (G) | Decoder sheet, "
            f"[decoder/ammx.md](../../decoder/ammx.md) |"]
    if not p.sheet_only:
        out += [f"| The results above | (M, {MEASURED}) | `{TEST}`, V4 UniCorn: each "
                "instruction once on known data |"]
    out += ["", "## Differences from AmigaOS / AROS / 68060", "",
            "- The 68000-68060 have no AMMX.",
            "", "## Do / Don't", ""] + p.dos
    return f"ammx/{p.slug}.md", tidy(out)


def tidy(lines):
    text = "\n".join(ln.rstrip() for ln in lines)
    return re.sub(r"\n{3,}", "\n\n", text).strip("\n") + "\n"


def listing(prefix=""):
    """One table row per instruction, with the page that describes it."""
    out = ["| Instruction | Result | Page |", "|---|---|---|"]
    for p in PAGES:
        for k, _, op in p.table:
            out.append(f"| {shown(k)} | {op} | "
                       f"[{p.slug}.md]({prefix}{p.slug}.md) |")
    return out


def files():
    known = {k for p in PAGES for k in p.keys}
    missing = sorted(set(ROWS) - known)
    if missing:
        raise SystemExit("ammxpages.py: the decoder sheet has instructions that no "
                         f"page describes: {', '.join(missing)}")
    out = dict(render(p) for p in PAGES if p.table)
    text = frontmatter("AMMX: registers, instruction format and overview",
                       ["68080", "ammx", "simd", "encoding"],
                       [f"{OUT}/index.md", "core/cpu-68080/decoder/ammx.md",
                        "core/cpu-68080/decoder-reading-rules.md"])
    text += ["## Summary", "", "The 128-bit AMMX unit of the current core: 32 vector "
             "registers V0-V31, 3-operand instructions, and the list of all of them.",
             "", "## Details", "", FORMAT_MD, ""] + listing()
    text += ["", "## Differences from AmigaOS / AROS / 68060", "",
             "- The 68000-68060 have no AMMX.",
             "- Older documents and code show a 64-bit AMMX on data registers, with "
             "names that start with P (PAND, PADDB). It does not exist any more: "
             "see the names and opcodes above.",
             "", "## Do / Don't", "",
             "- DO use vector registers for moving and processing data, and data "
             "registers for control flow and counting (G, 2026-12-26).",
             "- DON'T branch on condition codes after an AMMX instruction: AMMX never "
             "changes them.",
             "- DON'T use an AMMX name that is not in the list above, even when an "
             "assembler accepts it: it encodes the removed 64-bit form."]
    out["ammx/ammx-format.md"] = tidy(text)
    return out
