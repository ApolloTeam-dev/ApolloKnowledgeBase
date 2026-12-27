#!/usr/bin/env python3
"""Document intake: convert Gunnar's "Simply 68080 coding guidelines"
(sources/official/coding-guidelines/coding.txt) into
core/cpu-68080/coding-guidelines.md.

  codingguide.py           regenerate core/cpu-68080/coding-guidelines.md
  codingguide.py --check   exit 1 if the generated file is out of date

The text is leading (CONTRIBUTING.md section 11) and published by the core
developer at http://apollo-core.com/coding.txt; tools/watch/gunnar_docs.py
checks that address every night. Never edit the generated file: change the
original, or this script, and regenerate. Uses only the Python standard
library.

The original is free-form text. This script keeps Gunnar's wording
verbatim and only adds structure: an all-capitals line ("CODING RULES:")
of two or more words becomes a heading, a numbered item ("3) try to make ...") a subheading, and
each part's text goes in a text block, unchanged except for trailing spaces
and runs of blank lines. A new version with a different layout still
converts: anything the script does not recognise stays in the text block of
the part before it.

Additions that Gunnar sends before they are in the published text are kept
in sources/official/coding-guidelines/additions.txt (relayed by WDrijver,
one "== YYYY-MM-DD: title" entry each) and follow the original in the
generated file. Remove an entry once the published coding.txt has it.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SOURCE = "sources/official/coding-guidelines/coding.txt"
ADDITIONS = "sources/official/coding-guidelines/additions.txt"
OUTFILE = "core/cpu-68080/coding-guidelines.md"
WATCH = "sources/official/watch.json"
URL = "http://apollo-core.com/coding.txt"
OWNER = "WDrijver"
with open(os.path.join(ROOT, "tools/cores.json"), encoding="utf-8") as _f:
    _CORES = json.load(_f)
LABEL = "alpha-beta" if _CORES["test"] else "official"
CORE = (_CORES["test"] or _CORES["official"])["core"]


def retrieved():
    """The date the current original was fetched, from sources/official/watch.json."""
    with open(os.path.join(ROOT, WATCH), encoding="utf-8") as f:
        for d in json.load(f)["documents"]:
            if d["path"] == SOURCE:
                return d["retrieved"]
    raise SystemExit(f"{SOURCE} is not listed in {WATCH}")


HEADING = re.compile(r"^[A-Z][A-Z0-9/&-]*(?: +[A-Z0-9/&-]+)+\s*:?\s*$")
ITEM = re.compile(r"^ ?(\d{1,2})\)\s+(\S.*)$")


def parts(text):
    """[(level, title, [lines])]: level 0 = before the first heading,
    1 = an all-capitals heading, 2 = a numbered item."""
    out = [[0, "", []]]
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        ln = raw.rstrip()
        if re.fullmatch(r"\*{5,}|-{5,}|={5,}", ln.strip()) and not out[-1][2]:
            continue
        if HEADING.match(ln):
            out.append([1, " ".join(ln.strip().rstrip(":").split()), []])
            continue
        m = ITEM.match(ln)
        if m and len(out) > 1:
            out.append([2, f"{m.group(1)}) " + " ".join(m.group(2).split()), [ln]])
            continue
        out[-1][2].append(ln)
    return out


def block(lines):
    """Lines as one text block: no leading, trailing or repeated blank lines."""
    body = []
    for ln in lines:
        if ln == "" and (not body or body[-1] == ""):
            continue
        body.append(ln)
    while body and body[-1] == "":
        body.pop()
    if not body:
        return []
    return ["```text"] + body + ["```", ""]


ENTRY = re.compile(r"^== (\d{4}-\d{2}-\d{2}): (\S.*)$")


def additions():
    """[(date, title, [lines])] from ADDITIONS: Gunnar's additions, relayed
    by WDrijver before they are in the published coding.txt. The lines above
    the first "== date: title" line describe the file and are skipped."""
    path = os.path.join(ROOT, ADDITIONS)
    if not os.path.isfile(path):
        return []
    out = []
    with open(path, encoding="utf-8") as f:
        for raw in f.read().replace("\r\n", "\n").split("\n"):
            m = ENTRY.match(raw.rstrip())
            if m:
                out.append((m.group(1), m.group(2).strip(), []))
            elif out:
                out[-1][2].append(raw.rstrip())
    return out


def build():
    with open(os.path.join(ROOT, SOURCE), encoding="utf-8") as f:
        text = f.read()
    ps = parts(text)
    adds = additions()
    title = next((ln.strip() for ln in ps[0][2] if ln.strip()), "Simply 68080 coding guidelines")
    ps[0][2] = [ln for ln in ps[0][2] if ln.strip() != title]
    date = retrieved()
    src = (f"Gunnar (core developer), {title}, coding.txt from {URL}, "
           f"retrieved {date}")
    lines = ["---", f'title: "{title} (core developer)"', "type: reference",
             f"owner: {OWNER}", "status: draft", "origin: official",
             "basis: [core-developer]", "components: [cpu-68080]", "applies_to:",
             f"  core: {LABEL}", "  os: [any]", f'confirmed_on: "{CORE}"',
             "tags: [68080, coding-guidelines, optimisation, gunnar]", "related:",
             "  - core/cpu-68080/index.md", "  - core/cpu-68080/decoder/index.md",
             "  - core/cpu-68080/prm/index.md",
             "  - core/best-practices/one-stream-per-loop.md",
             "  - core/best-practices/use-all-32-registers.md",
             "sources:", f'  - "{src}"']
    lines += [f'  - "Gunnar (core developer), addition to the coding guidelines: '
              f'{t}, relayed by WDrijver, {d} ({ADDITIONS})"' for d, t, _ in adds]
    lines += [f"generated_from: {SOURCE}", "---", "",
             f"<!-- GENERATED by tools/intake/codingguide.py from {SOURCE}. Do not edit: "
             "change the original or this script, and regenerate. -->", "",
             "## Summary", "",
             f"The core developer's own coding guidelines for the 68080, \"{title}\", "
             "verbatim. They rank above every other source in the knowledge base "
             "(source rank (G), AGENTS.md section 4): where another file says "
             "something different, these guidelines win.", "",
             "## Details", "",
             "### About the original", "",
             f"- Original: `{SOURCE}`, published by Gunnar at <{URL}> and "
             f"retrieved {date}. It is leading; this file is generated from it by "
             "`tools/intake/codingguide.py`, and a nightly check proposes an update "
             "as a pull request when the published text changes.",
             "- Gunnar's wording is kept as it is, including typing errors. The "
             "headings are added for navigation; each part's text is in a text block.",
             "- The text names no core. Some instructions it names, such as MOVE32, are "
             "only planned: check [decoder/index.md](decoder/index.md) (implemented "
             "or planned) and [prm/index.md](prm/index.md).",
             f"- Gunnar's additions that are not in the published text yet are in "
             f"`{ADDITIONS}`, relayed by WDrijver. They follow the original, under "
             "\"Additions relayed by WDrijver\".",
             ""]
    for level, head, body in ps:
        if level == 0:
            if any(x.strip() for x in body):
                lines += ["### Introduction", ""] + block(body)
            continue
        head = head.rstrip(".,;:!? ")   # markdownlint MD026; the text stays as it is
        lines += [("### " if level == 1 else "#### ") + head.replace("|", "\\|"), ""]
        lines += block(body[1:] if level == 2 else body)
    if adds:
        lines += ["### Additions relayed by WDrijver", "",
                  "Gunnar's additions to the guidelines, relayed by WDrijver before "
                  "they are in the published text, newest last. Worked out, and checked "
                  "against these guidelines: streaming in "
                  "[one-stream-per-loop.md](../best-practices/one-stream-per-loop.md), "
                  "the coding style with 32 registers in "
                  "[use-all-32-registers.md](../best-practices/use-all-32-registers.md).", ""]
        for d, t, body in adds:
            lines += [f"#### {t.rstrip('.,;:!? ')} (relayed {d})", ""] + block(body)
    lines += ["## Differences from AmigaOS / AROS / 68060", "",
              "These rules are for the 68080, not for the 68000-68060: what is "
              "good 68060 practice (unrolling, alignment code, `subq`/`bne` loops) "
              "may be wrong here. The guidelines recommend 68080-only instructions "
              "that a 68060 does not have.", "",
              "## Do / Don't", "",
              "- DO follow these guidelines first when writing 68080 code; they "
              "prevail over other knowledge base files.",
              "- DO check in the decoder map whether a recommended instruction is "
              "implemented in the target core before using it.",
              "- DON'T edit this file: it is generated from the original."]
    out = []
    for ln in lines:
        if ln == "" and out and out[-1] == "":
            continue
        out.append(ln.rstrip())
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


STATUS_RE = re.compile(r"^(status|last_verified):.*\n", re.M)


def keep_status(old, new):
    """Keep the status a maintainer gave the file while its body is unchanged."""
    if old is None or old.split("\n---\n", 1)[-1] != new.split("\n---\n", 1)[-1]:
        return new
    fields = "".join(m.group(0) for m in STATUS_RE.finditer(old))
    return STATUS_RE.sub("", new, count=1).replace(
        "origin: ", fields + "origin: ", 1) if fields else new


def main():
    path = os.path.join(ROOT, OUTFILE)
    old = open(path, encoding="utf-8").read() if os.path.isfile(path) else None
    new = keep_status(old, build())
    if "--check" in sys.argv:
        if old != new:
            print(f"out of date: {OUTFILE}", file=sys.stderr)
            sys.exit(1)
        print("OK")
        return
    if old != new:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
    print(f"Wrote {0 if old == new else 1} of 1 file(s): {OUTFILE}")


if __name__ == "__main__":
    main()
