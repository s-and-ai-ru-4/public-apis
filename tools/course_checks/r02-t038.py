#!/usr/bin/env python3
"""R02-T038 - Check the list's formatting: Science & Math [README.md].

Validates one category section against the contribution guide
(CONTRIBUTING.md at the pinned commit) and the repository's own validator
(``scripts/validate/format.py``):

* heading hierarchy: the category is a ``###`` heading listed in the Index,
  followed by the table header and the ``|:---|`` separator row;
* table syntax: five columns, each padded with exactly one space, title as
  ``[Name](link)``, accepted Auth/HTTPS/CORS values;
* descriptions: start with a capital letter, no trailing punctuation,
  at most 100 characters; names must not end with " API";
* ordering: alphabetical, case-insensitive, as format.py checks it.

Every problem is reported with its source line (``L2114: ...``).  When the
only problem is ordering, the tool prints the proposed re-ordering as a
unified diff in which each row is moved *unchanged* -- non-English text and
Markdown links are preserved byte-for-byte.  Advisory notes (such as a TLD
in the name) are printed as warnings and do not fail the check.

Usage::

    python3 tools/course_checks/r02-t038.py --self-test
    python3 tools/course_checks/r02-t038.py [--readme PATH | --rev COMMIT] [--json]

Standard library only; no network access.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path
from string import punctuation
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue as cat  # noqa: E402

TASK = "r02-t038"
CATEGORY = "Science & Math"
SELECTED = ["arcsecond.io", "arXiv", "Botlero"]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / TASK

HEADER_RE = re.compile(r"^\|?\s*API\s*\|\s*Description\s*\|\s*Auth\s*\|\s*HTTPS\s*\|\s*CORS\s*\|\s*$")
SEPARATOR_RE = re.compile(r"^\|(\s*:?-{3,}:?\s*\|){5}\s*$")
BACK_TO_INDEX = "**[⬆ Back to Index](#index)**"
TRAILING = punctuation.replace("()", "")  # same rule as format.py: a closing ')' is allowed
TLD_RE = re.compile(r"\.(com|io|org|net|dev|ai|co|app|me|info)$", re.I)


def _msg(line: int, text: str) -> str:
    return f"L{line:04d}: {text}"


def check_section(text: str, category: str = CATEGORY) -> Dict[str, object]:
    errors: List[str] = []
    warnings: List[str] = []
    sections = cat.parse_sections(text)
    matches = [s for s in sections if s.title == category]
    if not matches:
        return {"errors": [f"L0000: section '{category}' not found"], "warnings": [], "diff": ""}
    sec = matches[0]

    # heading hierarchy
    if sec.level != 3:
        errors.append(_msg(sec.line, f"category heading must be '### {category}' (found level {sec.level})"))
    if len(matches) > 1:
        errors.append(_msg(matches[1].line, f"heading '{category}' is repeated"))
    index = next((s for s in sections if s.title == "Index"), None)
    if index is not None and not any(re.match(r"^\s*\*\s\[" + re.escape(category) + r"\]\(#", l)
                                     for _, l in index.lines):
        errors.append(_msg(sec.line, f"'{category}' is not listed in the Index"))
    body = [(n, l) for n, l in sec.lines if l.strip()]
    if not body or not HEADER_RE.match(body[0][1]):
        line = body[0][0] if body else sec.line
        errors.append(_msg(line, "table header must be 'API | Description | Auth | HTTPS | CORS |'"))
    if len(body) < 2 or not SEPARATOR_RE.match(body[1][1]):
        line = body[1][0] if len(body) > 1 else sec.line
        errors.append(_msg(line, "table separator row must be '|:---|:---|:---|:---|:---|'"))
    if not any(l.strip() == BACK_TO_INDEX for _, l in sec.lines):
        warnings.append(_msg(sec.line, "section has no 'Back to Index' link"))

    # rows
    for e in sec.entries:
        for p in e.errors + cat.padding_problems(e) + cat.url_problems(e) + cat.validate_values(e):
            errors.append(_msg(e.line, p))
        if e.description:
            if e.description[0].upper() != e.description[0]:
                errors.append(_msg(e.line, "description must start with a capital letter"))
            if e.description[-1] in TRAILING:
                errors.append(_msg(e.line, f"description must not end with '{e.description[-1]}'"))
        if e.name.upper().endswith(" API"):
            errors.append(_msg(e.line, "name must not end with ' API'"))
        if TLD_RE.search(e.name):
            warnings.append(_msg(e.line, f"name '{e.name}' contains a TLD; CONTRIBUTING.md asks to drop it "
                                         "unless it is the official brand - review manually"))
    # ordering
    named = [e for e in sec.entries if e.name]
    diff = ""
    for a, b in zip(named, named[1:]):
        if cat.sort_key(a.name) > cat.sort_key(b.name):
            errors.append(_msg(b.line, f"'{b.name}' must come before '{a.name}' (alphabetical, case-insensitive)"))
    if any("alphabetical" in e for e in errors):
        rows = [e.raw for e in sec.entries]
        proposed = [e.raw for e in sorted(sec.entries, key=lambda e: cat.sort_key(e.name))]
        first = sec.entries[0].line
        diff = "".join(difflib.unified_diff(
            [r + "\n" for r in rows], [r + "\n" for r in proposed],
            fromfile=f"README.md (lines {first}-{sec.entries[-1].line})",
            tofile="README.md (proposed order)", n=1))
    return {"task": TASK, "category": category, "heading_line": sec.line,
            "entries": len(sec.entries), "errors": errors, "warnings": warnings, "diff": diff,
            "proposed_rows": ([e.raw for e in sorted(sec.entries, key=lambda e: cat.sort_key(e.name))]
                              if diff else [])}


def render(res: Dict[str, object]) -> str:
    out = [f"# {TASK}: formatting - {res['category']}", "",
           f"Heading at line {res.get('heading_line')}, {res.get('entries')} entries.", "", "## Errors", ""]
    out += [f"- {e}" for e in res["errors"]] or ["None."]
    out += ["", "## Warnings (advisory)", ""]
    out += [f"- {w}" for w in res["warnings"]] or ["None."]
    out += ["", "## Proposed edit", ""]
    out += (["```diff", res["diff"].rstrip("\n"), "```"] if res["diff"] else ["None."])
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------

def self_test() -> int:
    checks = []

    def check(label: str, cond: bool) -> None:
        checks.append((label, bool(cond)))

    good = (FIXTURES / "valid.md").read_text(encoding="utf-8")
    bad = (FIXTURES / "malformed.md").read_text(encoding="utf-8")
    order = (FIXTURES / "unordered.md").read_text(encoding="utf-8")

    rg = check_section(good)
    check("valid fixture (incl. non-English text) has no errors", rg["errors"] == [])
    check("TLD in name is a warning, not an error",
          any("arcsecond.io" in w for w in rg["warnings"]) and rg["errors"] == [])

    rb = check_section(bad)
    expect = {
        8: "padded with exactly one space",
        9: "expected 5 columns",
        10: "must not end with '.'",
        11: "must start with a capital letter",
        12: "title must be a single Markdown link",
        13: "Auth 'Token' is not one of",
        14: "name must not end with ' API'",
    }
    for line, text in expect.items():
        check(f"malformed fixture rejected at source line {line}: {text}",
              any(e.startswith(f"L{line:04d}:") and text in e for e in rb["errors"]))
    check("malformed separator row is rejected with its line",
          any(e.startswith("L0007:") and "separator" in e for e in rb["errors"]))
    check("heading missing from Index is rejected",
          any("not listed in the Index" in e for e in rb["errors"]))

    ro = check_section(order)
    sec = cat.find_section(order, CATEGORY)
    line_of = {e.name: e.line for e in sec.entries}
    check("out-of-order row is reported at its source line",
          any(e.startswith(f"L{line_of['arXiv']:04d}: 'arXiv' must come before") for e in ro["errors"]))
    original = sorted(e.raw for e in sec.entries)
    check("proposed edit only re-orders rows (each row preserved byte-for-byte)",
          sorted(ro["proposed_rows"]) == original)
    check("proposed order follows the documented case-insensitive rule",
          [cat.parse_entry(0, r).name.upper() for r in ro["proposed_rows"]]
          == sorted(cat.parse_entry(0, r).name.upper() for r in ro["proposed_rows"]))
    check("non-English text survives in the proposed rows",
          any("数学" in r for r in ro["proposed_rows"]) and any("Ångström" in r for r in ro["proposed_rows"]))
    check("Markdown links survive in the proposed rows",
          any("](https://en.wikipedia.org/wiki/Constant_(mathematics))" in r for r in ro["proposed_rows"]))
    check("proposed edit is shown as a diff", ro["diff"].startswith("---"))

    try:
        text = cat.read_text()
        real = check_section(text)
        sel_lines = {f"L{e.line:04d}:" for e in cat.find_section(text, CATEGORY).entries
                     if e.name in SELECTED}
        check("real README: all selected entries found", len(sel_lines) == len(SELECTED))
        check("real README: selected entries produce no errors",
              not any(e[:6] in sel_lines for e in real["errors"]))
    except OSError as exc:  # pragma: no cover
        check(f"real README readable ({exc})", False)

    failed = [label for label, ok in checks if not ok]
    for label, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {label}")
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
    return 1 if failed else 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--readme")
    p.add_argument("--rev")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    res = check_section(cat.read_text(a.readme, a.rev))
    print(json.dumps(res, indent=2, ensure_ascii=False) if a.json else render(res), end="")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
