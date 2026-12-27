#!/usr/bin/env python3
"""Validate frontmatter, file naming and folder placement of all KB files.
Rules: see CONTRIBUTING.md sections 2-4."""
import datetime
import os
import re
import sys

import yaml

from kblib import (CORES, HANDLE_RE, ROOT, SCHEMA, STATEMENT_RE, content_files,
                   core_statement, expected_type, frontmatter, maintainers, read, report)

# The allowed values and patterns come from tools/schema.json, which the
# ApolloKnowledgeBase-Manager wizard reads too.
TYPES = set(SCHEMA["types"])
STATUSES = set(SCHEMA["statuses"])
ORIGINS = set(SCHEMA["origins"])
COMPONENTS = set(SCHEMA["components"])
OSES = set(SCHEMA["oses"])
MODES = set(SCHEMA["modes"])
BOARDS = set(SCHEMA["boards"])
# Kinds of source, highest rank first (CONTRIBUTING.md section 4).
BASES = list(SCHEMA["bases"])
# A label from core_labels, or the old notation ("Core 12841+").
CORE_RE = re.compile(SCHEMA["core_pattern"])
CORE_LABELS = set(SCHEMA["core_labels"])
# The covered cores by label, and the newest of them: measurements on that one
# are official, older ones provisional.
SLOTS = {label: CORES[key]["core"] for label, key in
         (("official", "official"), ("alpha-beta", "test")) if CORES[key]}
CURRENT_CORE = max(SLOTS.values(), key=lambda c: int(c.split()[1]))
# Files not confirmed on a covered core yet. They keep the old notation.
UNCONFIRMED_FILE = "tools/cores_unconfirmed.txt"
UNCONFIRMED = {ln.strip() for ln in read(UNCONFIRMED_FILE).splitlines()
               if ln.strip() and not ln.startswith("#")}
# Core numbers in a text: "Core 12981", "cores 12942 and 12952", "r12981",
# "12981+". Five digits after 1, so $ addresses and sizes don't match.
CORE_TEXT_RE = re.compile(r"\b[Cc]ores?\s+(1[0-9]{4})\b(?:(?:\s*(?:,|and|or|to|-|–)\s*)(1[0-9]{4})\b)?")
M_TAG_RE = re.compile(r"\(M[),]")
M_CORE_RE = re.compile(r"\(M,\s*Core (\d{5})\)")   # (M, Core 12870): measured on that core
ONE_CORE_RE = re.compile(r"Core (\d{5})")
CURRENT = int(ONE_CORE_RE.fullmatch(CURRENT_CORE).group(1))
PROVISIONAL = []    # (path, core): measurements older than the newest core
REQUIRED = list(SCHEMA["required"])
NEEDS_SOURCES = set(SCHEMA["needs_sources"])

KEBAB_RE = re.compile(SCHEMA["kebab_pattern"])
LESSON_RE = re.compile(SCHEMA["lesson_pattern"])


def check_values(at, key, allowed):
    """Check applies_to.<key>: a non-empty list of allowed values, where
    'any' stands alone."""
    values = at[key]
    if not isinstance(values, list) or not values:
        return [f"applies_to.{key} must be a non-empty list"]
    errs = [f"invalid {key} '{v}'" for v in values if v not in allowed]
    if "any" in values and len(values) > 1:
        errs.append(f"applies_to.{key} 'any' cannot be combined with other "
                    "values")
    return errs


def has_placeholder(value):
    if isinstance(value, str):
        return "<" in value and ">" in value
    if isinstance(value, list):
        return any(has_placeholder(v) for v in value)
    if isinstance(value, dict):
        return any(has_placeholder(v) for v in value.values())
    return False


def check(path):
    errs = []
    name = os.path.basename(path)
    top = path.split(os.sep)[0]
    expected = expected_type(path)

    if expected is None:
        return [f"file is outside the known content folders ({top}/)"]

    if top == "lessons":
        if not LESSON_RE.match(name):
            errs.append("lesson file name must be YYYY-MM-project-name.md")
    elif not KEBAB_RE.match(name):
        errs.append("file name must be lowercase kebab-case ending in .md")

    try:
        fm, body = frontmatter(read(path))
    except yaml.YAMLError as e:
        return errs + [f"invalid YAML frontmatter: {e}"]
    if fm is None:
        return errs + ["missing frontmatter (file must start with ---)"]

    for key in REQUIRED:
        if key not in fm or fm[key] in (None, "", []):
            errs.append(f"missing required field '{key}'")

    if has_placeholder(fm):
        errs.append("frontmatter still contains <placeholder> text")

    t = fm.get("type")
    if t is not None:
        if t not in TYPES:
            errs.append(f"invalid type '{t}'")
        elif t != expected:
            errs.append(f"type '{t}' does not belong in "
                        f"{os.path.dirname(path)}/ (expected '{expected}')")

    owner = fm.get("owner")
    if owner is not None and not (isinstance(owner, str)
                                  and HANDLE_RE.match(owner)):
        errs.append("owner must be a single GitHub handle")

    status = fm.get("status")
    if status is not None and status not in STATUSES:
        errs.append(f"invalid status '{status}'")

    origin = fm.get("origin")
    if origin is not None and origin not in ORIGINS:
        errs.append(f"invalid origin '{origin}'")

    # Document intake (CONTRIBUTING.md section 11) is for maintainers only.
    if origin == "official" and isinstance(owner, str) \
            and owner.lstrip("@") not in maintainers():
        errs.append("origin 'official' requires a maintainer as owner")
    gf = fm.get("generated_from")
    if gf is not None:
        if origin != "official":
            errs.append("generated_from requires origin 'official'")
        if not (isinstance(gf, str) and gf.startswith("sources/official/")):
            errs.append("generated_from must be a path in sources/official/")
        elif not os.path.isfile(os.path.join(ROOT, gf)):
            errs.append(f"generated_from points to missing file '{gf}'")

    if t == "lesson" and status not in (None, "draft", "deprecated"):
        errs.append("lessons stay draft (or deprecated)")

    comps = fm.get("components")
    if comps is not None:
        if not isinstance(comps, list):
            errs.append("components must be a list")
        else:
            for c in comps:
                if c not in COMPONENTS:
                    errs.append(f"invalid component '{c}'")

    at = fm.get("applies_to")
    if at is not None:
        if not isinstance(at, dict) or not {"core", "os"} <= set(at):
            errs.append("applies_to must contain 'core' and 'os'")
        else:
            errs += check_values(at, "os", OSES)
            if "mode" in at:
                errs += check_values(at, "mode", MODES)
            if "board" in at:
                errs += check_values(at, "board", BOARDS)
            core = at.get("core")
            if not (isinstance(core, str) and CORE_RE.match(core)):
                errs.append(f"invalid core '{core}': use "
                            + ", ".join(SCHEMA["core_examples"]))
            else:
                m = re.match(r"^Core (\d+)-(\d+)$", core)
                if m and int(m.group(1)) >= int(m.group(2)):
                    errs.append(f"core range '{core}' must go from low to high")
                errs += check_core(path, core, fm, body or "")

    basis = fm.get("basis")
    if basis is not None:
        if not isinstance(basis, list) or not basis:
            errs.append("basis must be a non-empty list")
        else:
            errs += [f"invalid basis '{b}'" for b in basis if b not in BASES]

    # Measurements: official on the newest covered core, provisional on an older core
    # (CONTRIBUTING.md section 4).
    measured = isinstance(basis, list) and "measured" in basis
    mo = fm.get("measured_on")
    m = ONE_CORE_RE.fullmatch(mo) if isinstance(mo, str) else None
    if measured and not m:
        errs.append(f"basis 'measured' needs measured_on: \"Core NNNNN\", the "
                    f"oldest core of its measurements (found {mo!r})")
    elif measured:
        oldest = int(m.group(1))
        tags = [int(c) for c in M_CORE_RE.findall(body or "")]
        for c in sorted(set([oldest] + tags)):
            if c > CURRENT:
                errs.append(f"Core {c} is newer than the newest covered core ({CURRENT_CORE}): "
                            "only WDrijver declares a new core, in tools/cores.json")
        if tags and min(tags) < oldest:
            errs.append(f"measured_on must be the oldest core of the file's "
                        f"measurements: (M, Core {min(tags)}) is older than {mo}")
        if oldest < CURRENT:
            PROVISIONAL.append((path, mo))
    if mo is not None and not measured:
        errs.append("measured_on is only for files whose basis has 'measured'")
    if not measured and M_TAG_RE.search(body or ""):
        errs.append("an (M) fact needs 'measured' in basis and measured_on")

    lv = fm.get("last_verified")
    if status == "verified" and not lv:
        errs.append("status 'verified' requires last_verified")
    if lv and not isinstance(lv, datetime.date):
        errs.append("last_verified must be a date (YYYY-MM-DD)")

    if t in NEEDS_SOURCES and status in ("reviewed", "verified") \
            and not fm.get("sources"):
        errs.append(f"type '{t}' needs sources before it can be {status}")

    if status == "deprecated":
        sb = fm.get("superseded_by")
        if not sb:
            errs.append("status 'deprecated' requires superseded_by")
        elif not os.path.isfile(os.path.join(ROOT, sb)):
            errs.append(f"superseded_by points to missing file '{sb}'")

    errs += check_distilled(path, fm, t)

    related = fm.get("related") or []
    if not isinstance(related, list):
        errs.append("related must be a list")
    else:
        for r in related:
            if not os.path.isfile(os.path.join(ROOT, str(r))):
                errs.append(f"related points to missing file '{r}'")

    return errs


def check_core(path, core, fm, body):
    """The core label, confirmed_on, and no other core numbers in the text
    (CONTRIBUTING.md section 4, "Cores")."""
    posix = path.replace(os.sep, "/")
    if posix.startswith("lessons/"):
        return []
    in_core = posix.startswith("core/")
    if posix in UNCONFIRMED:
        return []
    errs = []
    if core not in CORE_LABELS:
        errs.append(f"applies_to.core '{core}' is the old notation: use a label "
                    "(official, alpha-beta, both), and only for what was "
                    "confirmed on that core")
        return errs
    needed = {"official": ["official"], "alpha-beta": ["alpha-beta"],
              "both": ["official", "alpha-beta"], "any": []}[core]
    for label in needed:
        if label not in SLOTS:
            errs.append(f"applies_to.core '{core}': there is no {label} core "
                        "in tools/cores.json")
    if core == "any" and in_core:
        errs.append("applies_to.core 'any' is not allowed under core/: "
                    "label the core it was confirmed on")
    on = fm.get("confirmed_on")
    m = ONE_CORE_RE.fullmatch(on) if isinstance(on, str) else None
    if core == "any":
        if on is not None:
            errs.append("confirmed_on is only for files with a core label")
    elif not m:
        errs.append(f"core label '{core}' needs confirmed_on: \"Core NNNNN\" "
                    f"(found {on!r})")
    elif int(m.group(1)) > CURRENT:
        errs.append(f"confirmed_on {on} is newer than {CURRENT_CORE}")
    allowed = {c["core"].split()[1] for c in (CORES["official"], CORES["test"]) if c}
    allowed |= {c["reports"].split()[1] for c in (CORES["official"], CORES["test"])
                if c and c.get("reports")}
    other = {n for pair in CORE_TEXT_RE.findall(body) for n in pair if n} - allowed
    if other:
        errs.append("names cores the knowledge base does not cover: "
                    + ", ".join(sorted(other)))
    return errs


def check_guides():
    """AGENTS.md and README.md name the covered cores: agents and the
    question page read them, not tools/cores.json. And the list of
    unconfirmed files holds only files that exist."""
    errs = []
    for name in ("AGENTS.md", "README.md"):
        m = STATEMENT_RE.search(read(name))
        if not m or m.group(0) != m.group(1) + core_statement(CORES) + m.group(2):
            errs.append((name, "the text about the covered cores does not match "
                               "tools/cores.json: run tools/newcore.py --statement"))
    for p in sorted(UNCONFIRMED):
        if not os.path.isfile(os.path.join(ROOT, p)):
            errs.append((UNCONFIRMED_FILE, f"lists missing file '{p}'"))
    return errs


def check_distilled(path, fm, t):
    """distilled_into: only on lessons, a list of existing files, and each of
    those files names the lesson in its sources (CONTRIBUTING.md section 7)."""
    if "distilled_into" not in fm:
        return []
    if t != "lesson":
        return ["distilled_into is only for lessons"]
    targets = fm["distilled_into"]
    if not isinstance(targets, list):
        return ["distilled_into must be a list"]
    lesson = path.replace(os.sep, "/")
    errs = []
    for d in targets:
        if not os.path.isfile(os.path.join(ROOT, str(d))):
            errs.append(f"distilled_into points to missing file '{d}'")
            continue
        try:
            sources = (frontmatter(read(str(d)))[0] or {}).get("sources") or []
        except yaml.YAMLError:
            sources = []
        if not any(lesson in str(s) for s in sources):
            errs.append(f"distilled_into: '{d}' does not name {lesson} in its sources")
    return errs


def main():
    errors = check_guides()
    for path in content_files():
        errors += [(path, e) for e in check(path)]
    print(f"{len(UNCONFIRMED)} files not confirmed on a covered core yet "
          f"({UNCONFIRMED_FILE})")
    # Measurements older than the newest core are allowed but provisional
    # (CONTRIBUTING.md section 4): listed, not failed.
    for path, core in PROVISIONAL:
        print(f"::warning file={path}::provisional measurement(s) from {core}; "
              f"official only when measured again on {CURRENT_CORE}")
        print(f"{path}: provisional measurement(s) from {core}", file=sys.stderr)
    report(errors)


if __name__ == "__main__":
    main()
