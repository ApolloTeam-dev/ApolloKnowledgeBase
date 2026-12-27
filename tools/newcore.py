#!/usr/bin/env python3
"""Move the knowledge base to a new core (CONTRIBUTING.md section 9).

Run it only when WDrijver has declared the core.

  newcore.py --core 13010 --level beta --sheet decoder_cpu.ods \\
             --changed MOVE16C --changed '$DFF390' \\
             --archive ../ApolloKnowledgeBase-Archive --report build/newcore.md
  newcore.py --official          the current test core becomes the official release
  newcore.py --statement         only rewrite the core text in AGENTS.md and README.md

  --sheet FILE | --sheet-unchanged
               the decoder sheet of the new core, or the core developer's word that
               the present sheet still holds. One of the two is required.
  --changed    an instruction or register that changes without a trace in the
               sheet: from the core developer's change notes or a test. Repeat it.
  --reports    the number the core register gives, when it differs
  --archive    a clone of the team's archive repository, for the removed pages

What it does by itself:

1. tools/cores.json, the core note of the sheet, and the core number in the texts.
2. Regenerates the pages. An instruction that the sheet dropped or marks as planned
   disappears, and test results of the old core are no longer called measured.
3. Compares the decoder tables before and after. A hand-written page named after
   a removed instruction goes to the archive.
4. Any other page with a core label that names a removed or changed instruction, or
   that rests on a measurement of the old core, loses its label: it says "not
   confirmed" and goes into tools/cores_unconfirmed.txt.
5. Pages that no change touches stay, with the core they were confirmed on
   (WDrijver, 2026-12-27).

The report lists all of that and the work left for a person. Nothing is committed.
Needs git and PyYAML. It refuses to start with uncommitted changes, so
`git checkout . && git clean -fd core` undoes a run."""
import argparse
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys

from kblib import (CORES, ROOT, STATEMENT_RE, content_files, core_statement,
                   frontmatter, read)

sys.path.insert(0, os.path.join(ROOT, "tools", "intake"))
sys.path.insert(0, os.path.join(ROOT, "tools", "watch"))
import covered_core  # noqa: E402
import gunnar_docs  # noqa: E402

DECODER = "core/cpu-68080/decoder"
SHEET = "sources/official/cpu-decoder/decoder_cpu.ods"
WATCH = "sources/official/watch.json"
LIST = "tools/cores_unconfirmed.txt"
CONVERTERS = ("cpudecoder.py", "codingguide.py", "prm68080.py", "sagaregs.py")
AVAILABLE = ("yes", "drawbacks")


def write(path, text):
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(text)


def write_json(path, data):
    write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def remove(path):
    os.remove(os.path.join(ROOT, path))


def statement(cores):
    for name in ("AGENTS.md", "README.md"):
        write(name, STATEMENT_RE.sub(
            lambda m: m.group(1) + core_statement(cores) + m.group(2), read(name)))


def number_pages():
    """The texts that name the current core, except the generated pages."""
    fixed = ["AGENTS.md", "README.md", "CONTRIBUTING.md",
             ".github/ISSUE_TEMPLATE/lesson.yml"]
    fixed += [os.path.relpath(p, ROOT)
              for p in glob.glob(os.path.join(ROOT, "templates", "files", "*.md"))]
    return fixed


def renumber(text, old, new, old_level, new_level):
    """The new core instead of the old one. A bare number stays: in an evidence
    table it is the core of the measurement."""
    text = text.replace(f"{old} ({old_level})", f"{new} ({new_level})")
    return re.sub(rf"\b([Cc]ore\s+){old.split()[1]}\b", rf"\g<1>{new.split()[1]}", text)


def decoder_rows():
    """{instruction: cells} of all decoder tables. The key is the full name in
    the sheet, a second row with the same name gets a number."""
    rows = {}
    for path, text in gunnar_docs.generated_files(DECODER).items():
        if path.endswith("/index.md"):
            continue
        head = gunnar_docs.header(text)
        col = head.index("In this core") if "In this core" in head else None
        for key, cells in gunnar_docs.table_rows(text).items():
            have = col is None or cells[col] in AVAILABLE
            # The words and the availability; not the pipes and the remarks.
            rows[f"{os.path.basename(path)} {key}"] = (have, tuple(cells[1:3]))
    return rows


def compare(before, after):
    """The names that the new sheet removed, added and changed."""
    def name(key):
        return key.split(" ", 1)[1].split(" #")[0]
    had = {k for k, r in before.items() if r[0]}
    has = {k for k, r in after.items() if r[0]}
    left = {name(k) for k in has}
    removed = {name(k) for k in had - has} - left
    changed = {name(k) for k in had & has if before[k][1] != after[k][1]}
    # One of several forms with the same name is gone.
    changed |= {name(k) for k in had - has} & left
    return removed, {name(k) for k in has - had} - {name(k) for k in had}, changed


def mnemonic(name):
    """"VSUB.w" -> "VSUB", "MOVE.L Bn,(ea)" -> "MOVE.L": a common mnemonic keeps
    its size, or every page would match."""
    m = re.match(r"\$?[A-Za-z0-9]+(\.[A-Za-z]+)?", name)
    if not m:
        return None
    word = m.group(0).upper()
    base = word.split(".")[0]
    return word if base in ("MOVE", "ADD", "SUB", "CMP", "AND", "OR", "EOR") else base


def mentions(text, words):
    """The words a page names. Capitals, or lower case inside code."""
    code = " ".join(re.findall(r"```.*?```|`[^`\n]+`", text, re.S))
    found = set()
    for w in words:
        pat = rf"(?<![\w$.]){re.escape(w)}(?![\w])"
        if re.search(pat, text) or re.search(pat, code, re.I):
            found.add(w)
    return found


def is_generated(text):
    return "<!-- GENERATED by tools/" in text


def archive_page(archive, folder, path):
    if archive:
        to = os.path.join(archive, folder, path)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        with open(to, "w", encoding="utf-8") as f:
            f.write(subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, check=True,
                                   capture_output=True, encoding="utf-8").stdout)


def archive_row(archive, folder, paths, reason):
    readme = os.path.join(archive, "README.md")
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, check=True,
                            capture_output=True, text=True).stdout.strip()
    with open(readme, encoding="utf-8") as f:
        lines = f.read().split("\n")
    last = max(i for i, ln in enumerate(lines) if ln.startswith("|"))
    lines.insert(last + 1, f"| `{folder}` ({len(paths)}) | {datetime.date.today()} | "
                           f"{commit} | {reason} |")
    with open(readme, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def convert():
    """Run the converters. The generated pages that disappeared are removed."""
    gone = []
    for script in CONVERTERS:
        r = subprocess.run([sys.executable, f"tools/intake/{script}"], cwd=ROOT,
                           capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"{script} stopped:\n{(r.stdout + r.stderr).strip()}\n\n"
                             "Fix the converter (a new instruction needs a page), commit "
                             "that, undo this run and start again.")
        gone += re.findall(r"^not generated any more, remove by hand: (\S+)$", r.stdout, re.M)
    for path in gone:
        remove(path)
    return gone


def codeowners():
    subprocess.run([sys.executable, "tools/generate_codeowners.py"], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)


def unconfirmed():
    return [ln for ln in read(LIST).splitlines() if ln.strip() and not ln.startswith("#")]


def list_unconfirmed(paths, gone=()):
    head = [ln for ln in read(LIST).splitlines() if ln.startswith("#")]
    keep = (set(unconfirmed()) | set(paths)) - set(gone)
    write(LIST, "\n".join(head + sorted(keep)) + "\n")


def new_test_core(args):
    if CORES["official"]:
        raise SystemExit("There is an official release. A test core beside it needs two "
                         "sets of generated pages, and the converters make one: build "
                         "that first.")
    old, new = CORES["test"], {"core": f"Core {args.core}", "level": args.level,
                               "reports": f"Core {args.reports}" if args.reports else None}
    if int(args.core) <= int(old["core"].split()[1]):
        raise SystemExit(f"Core {args.core} is not newer than {old['core']}")
    before = decoder_rows()

    # 1. The core, everywhere it is named.
    cores = dict(CORES, test=new)
    write_json("tools/cores.json", cores)
    watch = json.loads(read(WATCH))
    sheet = next(d for d in watch["documents"] if d["path"] == SHEET)
    sheet["core"] = new["core"]
    if args.sheet:
        shutil.copyfile(args.sheet, os.path.join(ROOT, SHEET))
        sheet["retrieved"] = datetime.date.today().isoformat()
    write_json(WATCH, watch)
    for name in number_pages():
        write(name, renumber(read(name), old["core"], new["core"], old["level"],
                             new["level"]))
    statement(cores)

    # 2. The generated pages, and 3. what the new sheet changed.
    gone = convert()
    removed, added, changed = compare(before, decoder_rows())
    changed |= set(args.changed)
    words = {n: mnemonic(n) for n in removed | changed}
    gone_words = {words[n] for n in removed} - {words[n] for n in changed}
    touched = set(words.values()) - {None}

    # 4. The pages with a core label.
    listed, dropped, look, renumbered = {}, {}, {}, []
    for path in list(content_files()):
        path = path.replace(os.sep, "/")
        text = read(path)
        fm, body = frontmatter(text)
        found = mentions(body, touched)
        named = os.path.basename(path)[:-3].upper().split("-")
        labelled = fm["applies_to"]["core"] in ("alpha-beta", "both")
        if path.startswith(DECODER + "/") or path == "core/cpu-68080/coding-guidelines.md":
            continue
        if path in unconfirmed():
            continue
        if not is_generated(text) and path.startswith("core/") and \
                gone_words & {named[0], "-".join(named)}:
            dropped[path] = ", ".join(sorted(gone_words & {named[0], "-".join(named)}))
            continue
        why = sorted(found)
        if fm.get("measured_on") == old["core"] and path.startswith("core/"):
            why.append(f"measured on {old['core']}")
        if why and labelled:
            # The tables of a generated page follow the sheet by themselves. The
            # page is in doubt when the change is not in the sheet, or when its
            # fixed text still names an instruction that is gone.
            doubt = {mnemonic(c) for c in args.changed} | gone_words
            if not is_generated(text) or (found & doubt and named != ["INDEX"]):
                listed[path] = ", ".join(why)
            else:
                look[path] = ", ".join(why)
        elif why:
            look[path] = ", ".join(why)
    for path in dropped:
        remove(path)
    list_unconfirmed(listed, list(gone) + list(dropped))
    covered_core.CORE = new["core"]
    covered_core.UNCONFIRMED_NOTE = f"**Not confirmed for {new['core']}"
    for path in content_files():
        path = path.replace(os.sep, "/")
        text = read(path)
        if is_generated(text):
            continue
        fm, body = frontmatter(text)
        head = text[:len(text) - len(body)]
        if path in listed:
            text = covered_core.unlabel(covered_core.unmeasure(text))
            head, body = text[:-len(frontmatter(text)[1])], frontmatter(text)[1]
            # What it says about the old core must not become a claim about the new one.
            body = body.replace(f"{old['core']} ({old['level']})", "an earlier core")
            body = re.sub(rf"\b[Cc]ore\s+{old['core'].split()[1]}\b", "an earlier core", body)
            write(path, head + body)
        else:
            new_body = renumber(body, old["core"], new["core"], old["level"], new["level"])
            if new_body != body:
                write(path, head + new_body)
                renumbered.append(path)
    convert()       # the generated pages that are on the list now
    codeowners()

    pages = list(gone) + sorted(dropped)
    folder = f"core-{old['core'].split()[1]}"
    for path in pages:
        archive_page(args.archive, folder, path)
    if pages and args.archive:
        archive_row(args.archive, folder, pages,
                    f"Removed for {new['core']}: {', '.join(sorted(removed))}")
    return report(old, new, args, removed, added, changed, pages, listed, look,
                  renumbered)


def report(old, new, args, removed, added, changed, pages, listed, look, renumbered):
    def section(title, items, none="None."):
        return [f"## {title}", ""] + ([f"- {i}" for i in items] or [none]) + [""]
    pair = [f"`{p}`: {w}" for p, w in sorted(listed.items())]
    out = [f"# {old['core']} ({old['level']}) → {new['core']} ({new['level']})", "",
           "Written by `tools/newcore.py`.", ""]
    out += section("Removed instructions", sorted(removed))
    out += section("New instructions", sorted(added))
    out += section("Changed instructions and registers", sorted(changed))
    out += section("Pages removed from the knowledge base",
                   [f"`{p}`" for p in pages])
    if pages and not args.archive:
        out += ["**Not archived:** no `--archive` was given.", ""]
    out += section("Pages now marked \"not confirmed\"", pair)
    out += section("Pages to look at: they name a change",
                   [f"`{p}`: {w}" for p, w in sorted(look.items())])
    out += section("Pages whose text names the core: only the number changed",
                   [f"`{p}`" for p in renumbered])
    out += ["## Left to do by hand", "",
            "- [ ] Correct each page marked \"not confirmed\", give it its core label back "
            f"and take it off `{LIST}`, or remove it",
            "- [ ] Look at the pages in the last two lists: does each sentence still hold?",
            "- [ ] Fix the links to removed pages (`tools/check_links.py`)" if pages else
            "- [ ] Nothing to do for links: no page was removed",
            "- [ ] Run the tests in `tools/v4/tests/` on the new core, then set `tested` in "
            "`tools/cores.json` and run the converters again",
            "- [ ] New or rewritten text needs WDrijver's approval; removals don't "
            "(WDrijver, 2026-12-27)", ""]
    return "\n".join(out)


def make_official():
    test = CORES["test"]
    if not test:
        raise SystemExit("there is no test core to declare official")
    cores = dict(CORES, official={k: v for k, v in test.items() if k != "level"}, test=None)
    write_json("tools/cores.json", cores)
    statement(cores)
    level = f"{test['core']} ({test['level']})"
    for name in number_pages():
        write(name, read(name).replace(level, f"{test['core']} (official)"))
    dropped = []
    for path in list(content_files()):
        text = read(path)
        label = frontmatter(text)[0]["applies_to"]["core"]
        if label == "official":         # only right for the previous official release
            remove(path)
            dropped.append(path)
        elif not is_generated(text):
            text = re.sub(r"^  core: (alpha-beta|both)$", "  core: official", text,
                          count=1, flags=re.M)
            write(path, text.replace(level, f"{test['core']} (official)"))
    convert()
    codeowners()
    return "\n".join([f"# {test['core']} is the official release", "",
                      "Pages of the previous official release, removed:", ""]
                     + ([f"- `{p}`" for p in dropped] or ["None."]) + [""])


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    what = ap.add_mutually_exclusive_group(required=True)
    what.add_argument("--core", metavar="NNNNN")
    what.add_argument("--official", action="store_true")
    what.add_argument("--statement", action="store_true")
    ap.add_argument("--level", choices=("alpha", "beta"))
    ap.add_argument("--reports", metavar="NNNNN")
    sheet = ap.add_mutually_exclusive_group()
    sheet.add_argument("--sheet", metavar="FILE")
    sheet.add_argument("--sheet-unchanged", action="store_true")
    ap.add_argument("--changed", action="append", default=[], metavar="NAME")
    ap.add_argument("--archive", metavar="DIR")
    ap.add_argument("--report", metavar="FILE")
    args = ap.parse_args()
    if args.statement:
        statement(CORES)
        return
    if args.core and not (re.fullmatch(r"\d{5}", args.core) and args.level
                          and (args.sheet or args.sheet_unchanged)):
        ap.error("--core needs five digits, --level, and --sheet or --sheet-unchanged")
    if args.sheet:
        with open(args.sheet, "rb") as f:
            gunnar_docs.validate("ods", f.read())
    if subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                      capture_output=True, text=True, check=True).stdout:
        raise SystemExit("commit or undo your changes first")
    text = make_official() if args.official else new_test_core(args)
    if args.report:
        os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)


if __name__ == "__main__":
    main()
