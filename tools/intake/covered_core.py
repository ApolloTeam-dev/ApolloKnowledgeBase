"""The covered core, for the converters in this folder (no output of its own).

The core comes from tools/cores.json. finish() brings a generated page in line
with what has been confirmed on that core, so that a new core changes the pages
without anyone editing them:

- a test result (M) counts only on the core the test last passed on
  ("tested" in tools/cores.json). On a newer core the result is no longer called
  measured, and the page says that the behaviour has not been tested there yet;
- a page in tools/cores_unconfirmed.txt loses its core label and says so."""
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

with open(os.path.join(ROOT, "tools/cores.json"), encoding="utf-8") as _f:
    CORES = json.load(_f)
_SLOT = "test" if CORES["test"] else "official"
CORE = CORES[_SLOT]["core"]
LABEL = "alpha-beta" if _SLOT == "test" else "official"
TESTED = CORES["tested"]

with open(os.path.join(ROOT, "tools/cores_unconfirmed.txt"), encoding="utf-8") as _f:
    UNCONFIRMED = {ln.strip() for ln in _f if ln.strip() and not ln.startswith("#")}

UNCONFIRMED_NOTE = f"**Not confirmed for {CORE}"


def note(text, line):
    """Put a line first under "## Details"."""
    return text.replace("## Details\n", f"## Details\n\n{line}\n", 1)


def unmeasure(text):
    """Test results of an older core: no longer called measured."""
    text = re.sub(r"^(basis: \[.*?)(?:, measured\b|\bmeasured, )", r"\1", text,
                  count=1, flags=re.M)
    text = re.sub(r"^measured_on: .*\n", "", text, count=1, flags=re.M)
    return re.sub(r"\(M(?:, Core \d{5})?\)", f"(not tested on {CORE} yet)", text)


def unlabel(text):
    """A page that is not confirmed on the covered core."""
    text = re.sub(r"^  core: .*$", '  core: "any"', text, count=1, flags=re.M)
    text = re.sub(r"^confirmed_on: .*\n", "", text, count=1, flags=re.M)
    if UNCONFIRMED_NOTE in text:
        return text
    return note(text, f"{UNCONFIRMED_NOTE}.** This page was written for an earlier "
                      "core and has not been checked against this one yet.")


def finish(path, text, tested=None):
    """The page as it holds on the covered core. tested: the key in "tested"."""
    if tested and TESTED[tested] != CORE and "\nmeasured_on: " in text:
        text = note(unmeasure(text), f"**Not tested on {CORE} yet.** The encodings "
                    "are those of its decoder sheet; what the instructions do was "
                    "last tested on an earlier core.")
    return unlabel(text) if path in UNCONFIRMED else text
