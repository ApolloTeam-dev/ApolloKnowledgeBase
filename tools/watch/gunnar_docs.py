#!/usr/bin/env python3
"""Nightly check of the core developer's documents (sources/official/watch.json).

  gunnar_docs.py --report FILE                 download, compare, update, report
  gunnar_docs.py --report FILE --local NAME=PATH ...
                                               use local files instead of
                                               downloading (testing)

For each document in sources/official/watch.json:

1. Download it from its address (plain http is fine on GitHub's runners).
2. Validate it, so that an error page, an empty answer or a broken file never
   replaces an original: text must be UTF-8 or ASCII with no HTML, and of a
   plausible size; a spreadsheet must be an OpenDocument spreadsheet with
   the sheets the converter reads.
3. Compare it byte for byte with the stored original. Same: nothing to do.
4. Different: replace the original, set 'retrieved' to today, run the
   document's converter (tools/intake/), and describe what changed. When the
   converter can't read the new version, the stored original is put back and
   the document counts as refused.

The report (Markdown) is the pull request description the workflow opens.
It lists, per changed document, the changes in the generated knowledge base
files (rows added, removed or changed in the decoder tables; a diff of the
text for the guidelines), the hand-written files that cite the document and
need a human check, and the steps left for the maintainer.

Outputs for GitHub Actions (in $GITHUB_OUTPUT, when set): changed=true|false,
failed=true|false, names=<changed documents>, refused=<documents that could
not be downloaded or were refused>. Exit status 0 unless the script itself
breaks: failures are reported, not raised, so that one document's outage does
not hide another document's update. The workflow fails the run at its end when
failed=true.

Uses only the Python standard library (plus git, for the citing files).
"""
import argparse
import ast
import datetime
import difflib
import io
import json
import os
import re
import subprocess
import sys
import urllib.request
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WATCH = "sources/official/watch.json"
SCHEMA = "tools/schema.json"
USER_AGENT = "ApolloKnowledgeBase-watch/1.0 (+https://github.com/ApolloTeam-dev/ApolloKnowledgeBase)"
ODS_MIME = b"application/vnd.oasis.opendocument.spreadsheet"
CPUDECODER = "tools/intake/cpudecoder.py"

# Hand-written files that rely on a document, found by these patterns in
# their sources: lines. They are not regenerated, so a human checks them.
CITED_AS = {
    "sources/official/coding-guidelines/coding.txt": r"coding guidelines|coding\.txt",
    "sources/official/cpu-decoder/decoder_cpu.ods": r"decoder sheet|decoder_cpu",
}


def rel(p):
    return os.path.join(ROOT, p)


def ods_tabs():
    """TABS of the converter: the names each needed sheet may have. Read from
    its source, as importing it converts the stored original."""
    with open(rel(CPUDECODER), encoding="utf-8") as f:
        for node in ast.parse(f.read()).body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "TABS":
                return ast.literal_eval(node.value)
    raise SystemExit(f"no TABS in {CPUDECODER}")


def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status != 200:
            raise ValueError(f"HTTP {r.status}")
        return r.read(), r.headers.get("Last-Modified", "")


def validate(kind, data):
    """Raise ValueError when data is not a plausible new version."""
    if len(data) < 200:
        raise ValueError(f"only {len(data)} bytes")
    if kind == "text":
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError("not UTF-8 text")
        if re.search(r"<\s*(html|body|head|!doctype)\b", text[:2000], re.I):
            raise ValueError("an HTML page, not the text file")
        if "68080" not in text:
            raise ValueError("does not mention the 68080")
    elif kind == "ods":
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
            mime = z.read("mimetype").strip()
            content = z.read("content.xml")
        except (zipfile.BadZipFile, KeyError) as e:
            raise ValueError(f"not an OpenDocument file ({e})")
        if mime != ODS_MIME:
            raise ValueError(f"not a spreadsheet ({mime.decode(errors='replace')})")
        have = re.findall(r'<table:table [^>]*table:name="([^"]*)"', content.decode("utf-8"))
        for names in ods_tabs().values():
            if not set(names) & set(have):
                raise ValueError(f"sheet {' or '.join(names)} missing; the file has "
                                 + ", ".join(have))
    else:
        raise ValueError(f"unknown kind {kind}")


def generated_files(gen):
    p = rel(gen)
    if os.path.isdir(p):
        return {os.path.join(gen, f): open(os.path.join(p, f), encoding="utf-8").read()
                for f in sorted(os.listdir(p)) if f.endswith(".md")}
    return {gen: open(p, encoding="utf-8").read()} if os.path.isfile(p) else {}


def table_rows(text):
    """{first cell: row} for the table rows of a generated file."""
    rows = {}
    for ln in text.split("\n"):
        if ln.startswith("| ") and not ln.startswith("|---"):
            cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
            if cells and cells[0] not in ("Instruction", "Part", "Topic"):
                key = cells[0]
                n = 2
                while key in rows:          # the same name twice: keep both
                    key = f"{cells[0]} #{n}"
                    n += 1
                rows[key] = cells
    return rows


def header(text):
    for ln in text.split("\n"):
        if ln.startswith("| Instruction"):
            return [c.strip() for c in ln.strip().strip("|").split(" | ")]
    return []


def describe_tables(before, after, keys=None):
    """Markdown lines: rows added, removed and changed, per generated file.
    The names of those rows are added to the set keys."""
    out = []
    for f in sorted(set(before) | set(after)):
        a, b = before.get(f, ""), after.get(f, "")
        if a == b:
            continue
        ra, rb = table_rows(a), table_rows(b)
        head = header(b) or header(a)
        lines = []
        for k in rb.keys() - ra.keys():
            lines.append(f"- Added: **{k}** ({' / '.join(rb[k][1:])})")
        for k in ra.keys() - rb.keys():
            lines.append(f"- Removed: **{k}**")
        for k in sorted(ra.keys() & rb.keys()):
            if ra[k] != rb[k]:
                diffs = []
                for i, (x, y) in enumerate(zip(ra[k], rb[k])):
                    if x != y:
                        col = head[i] if i < len(head) else f"column {i + 1}"
                        diffs.append(f"{col}: {x or '(empty)'} → {y or '(empty)'}")
                lines.append(f"- Changed: **{k}**: " + "; ".join(diffs))
        other = [ln for ln in difflib.unified_diff(
                     [x for x in a.split("\n") if not x.startswith("| ")],
                     [x for x in b.split("\n") if not x.startswith("| ")], lineterm="", n=0)
                 if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
        if keys is not None:
            keys.update(k.split(" #")[0] for k in (ra.keys() ^ rb.keys())
                        | {k for k in ra.keys() & rb.keys() if ra[k] != rb[k]})
        out.append(f"#### `{f}`")
        out.append("")
        out += sorted(lines) or ["- No table rows changed."]
        if other:
            out += ["", "Other lines:", "", "```diff"] + other[:60] + ["```"]
        out.append("")
    return out


def describe_text(old, new, limit=400):
    diff = list(difflib.unified_diff(old.split("\n"), new.split("\n"),
                                     "stored original", "published version", lineterm="", n=2))
    if len(diff) > limit:
        diff = diff[:limit] + [f"... {len(diff) - limit} more lines: see the PR's files"]
    return ["```diff"] + diff + ["```", ""]


def citing(path, generated):
    pat = CITED_AS.get(path)
    if not pat:
        return []
    r = subprocess.run(["git", "grep", "-l", "-i", "-E", pat, "--", "*.md"],
                       cwd=ROOT, capture_output=True, text=True)
    gen = generated.rstrip("/")
    return [f for f in r.stdout.split()
            if not f.startswith(gen) and not f.startswith(("lessons/", "templates/"))]


def mentioning(names, generated):
    """Hand-written files that mention one of the instructions in names."""
    words = sorted({m.group(0) for n in names
                    for m in [re.match(r"[A-Za-z][A-Za-z0-9]*", n)] if m and len(m.group(0)) > 2})
    if not words:
        return {}
    found = {}
    for w in words:
        r = subprocess.run(["git", "grep", "-l", "-i", "-w", "-F", w, "--", "*.md"],
                           cwd=ROOT, capture_output=True, text=True)
        for f in r.stdout.split():
            if not f.startswith((generated.rstrip("/"), "core/cpu-68080/prm/",
                                 "lessons/", "templates/", "sources/")):
                found.setdefault(f, set()).add(w)
    return found


def schema_core():
    with open(rel(SCHEMA), encoding="utf-8") as f:
        return json.load(f)["current_core"]


def raise_current_core(core):
    """Set current_core in tools/schema.json, keeping the file's layout."""
    p = rel(SCHEMA)
    text = open(p, encoding="utf-8").read()
    new = re.sub(r'("current_core":\s*")[^"]*(")', lambda m: m.group(1) + core + m.group(2), text, count=1)
    with open(p, "w", encoding="utf-8") as f:
        f.write(new)


def core_update(converter):
    """The decoder sheet's core release against current_core: raise current_core
    for a newer core and say what follows. Returns report lines."""
    r = subprocess.run([sys.executable, converter, "--core"], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode != 0:
        return ["**The converter could not determine the core:**", "", "```text",
                (r.stdout + r.stderr).strip()[-1500:], "```", ""]
    number, origin = r.stdout.strip().split(" ", 1)
    current = schema_core()
    cur = int(re.sub(r"\D", "", current))
    if origin != "sheet header":
        return [f"- The sheet names no core in its header, so the files were generated "
                f"for `current_core` ({current}). If this version belongs to a newer "
                "core, note it as `\"core\": \"Core NNNNN\"` with the sheet in "
                "`sources/official/watch.json` (or raise `current_core` in "
                "`tools/schema.json` for a new reference core) and run the converter "
                "again.", ""]
    if int(number) == cur:
        return [f"- The sheet names Core {number}, the current development core.", ""]
    if int(number) < cur:
        return [f"- **The sheet names Core {number}, older than `current_core` "
                f"({current}).** Check with the core developer before merging.", ""]
    raise_current_core(f"Core {number}")
    return [f"- **New development core: the sheet names Core {number}.** This PR "
            f"raises `current_core` in `tools/schema.json` from {current} to "
            f"Core {number}.",
            "- Measurements on the previous core are now provisional "
            "(CONTRIBUTING.md section 4): agents warn when they use them. "
            "`check_frontmatter` lists those files as warnings; measure them again "
            f"on Core {number} to make them official.",
            "- Check hand-written files that name the old core as the current one.", ""]


def write_watch(watch):
    with open(rel(WATCH), "w", encoding="utf-8") as f:
        json.dump(watch, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", required=True)
    ap.add_argument("--local", action="append", default=[], metavar="NAME=PATH")
    args = ap.parse_args()
    local = dict(x.split("=", 1) for x in args.local)

    with open(rel(WATCH), encoding="utf-8") as f:
        watch = json.load(f)
    today = datetime.date.today().isoformat()
    changed, failed, refused, sections = [], [], [], []

    for d in watch["documents"]:
        name, path, kind = d["name"], d["path"], d["kind"]
        try:
            if name in local:
                data, modified = open(local[name], "rb").read(), ""
            else:
                data, modified = download(d["url"])
            validate(kind, data)
        except Exception as e:  # noqa: BLE001 - every failure is reported
            failed.append(f"- **{name}** ({d['url']}): {e}")
            refused.append(name)
            continue
        old = open(rel(path), "rb").read() if os.path.isfile(rel(path)) else b""
        if data == old:
            continue
        before = generated_files(d["generated"])
        with open(rel(path), "wb") as f:
            f.write(data)
        was = dict(d)
        d["retrieved"] = today
        d.pop("core", None)     # a core noted by hand is for the old version only
        write_watch(watch)
        conv = subprocess.run([sys.executable, d["converter"]], cwd=ROOT,
                              capture_output=True, text=True)
        if conv.returncode != 0:
            # Nothing was generated: keep the version the files belong to.
            with open(rel(path), "wb") as f:
                f.write(old)
            d.clear()
            d.update(was)
            write_watch(watch)
            why = (conv.stdout + conv.stderr).strip().splitlines() or ["no output"]
            failed.append(f"- **{name}** ({d['url']}): a new version, but "
                          f"`{d['converter']}` can't read it: {why[-1]}")
            refused.append(name)
            continue
        after = generated_files(d["generated"])
        changed.append(name)
        sec = [f"### {name}", "",
               f"- Address: {d['url']}" + (f" (Last-Modified: {modified})" if modified else ""),
               f"- Original: `{path}`, {len(old)} → {len(data)} bytes",
               f"- Converter: `{d['converter']}`: " + (conv.stdout.strip().splitlines() or ["no output"])[-1],
               ""]
        if kind == "text":
            sec += ["#### Changes in the original", ""]
            sec += describe_text(old.decode("utf-8", "replace"), data.decode("utf-8", "replace"))
        sec += ["#### Changes in the generated files", ""]
        keys = set()
        sec += describe_tables(before, after, keys) or ["No generated file changed.", ""]
        cites = citing(path, d["generated"])
        named = {f: w for f, w in mentioning(keys, d["generated"]).items() if f not in cites}
        if cites:
            sec += ["#### Hand-written files that rely on this document", "",
                    "Not regenerated. Check each against the new version: the "
                    "core developer's documents prevail, so a file that now "
                    "contradicts them is fixed in this PR or straight after it.", ""]
            sec += [f"- `{c}`" for c in cites] + [""]
        if named:
            sec += ["#### Other files that mention a changed instruction", ""]
            sec += [f"- `{f}`: {', '.join(sorted(w))}" for f, w in sorted(named.items())] + [""]
        if kind == "ods":
            sec += ["#### Core release", ""] + core_update(d["converter"])
        sections += sec

    report = ["## Update of the core developer's documents", "",
              f"The nightly check (`tools/watch/gunnar_docs.py`, {today}) found a "
              "new version of: " + (", ".join(changed) or "nothing") + ".", "",
              "The originals are leading and prevail over other knowledge base "
              "files (AGENTS.md section 4). Generated files whose content changed "
              "are `draft` again; review them against the original and set "
              "`status: reviewed` (CONTRIBUTING.md section 11).", ""]
    report += sections
    if failed:
        report += ["### Not checked", "", "These could not be downloaded, or the new "
                   "version was refused; their stored originals are unchanged:", ""] + failed + [""]
    report += ["### Review checklist", "",
               "- [ ] The generated files match the original (spot-check the changes above)",
               "- [ ] Hand-written files listed above checked; conflicts fixed",
               "- [ ] Core release checked; on a new core, the files with now provisional measurements noted",
               "- [ ] Generated files set to `reviewed` where correct", ""]
    os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
    with open(args.report, "w", encoding="utf-8") as f:
        f.write("\n".join(report))

    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changed else 'false'}\n")
            f.write(f"failed={'true' if failed else 'false'}\n")
            f.write(f"names={', '.join(changed)}\n")
            f.write(f"refused={', '.join(refused)}\n")
    print("changed: " + (", ".join(changed) or ("none of the documents that could be checked"
                                                if failed else "none")))
    if failed:
        print("NOT CHECKED, failed or refused:\n" + "\n".join(failed))


if __name__ == "__main__":
    main()
