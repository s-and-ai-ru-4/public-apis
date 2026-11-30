#!/usr/bin/env python3
"""R02-T034 - Check category placement: Jobs [README.md].

Maps the selected entries to the ``Jobs`` category and flags

* entries whose name/description show no sign of the category's subject
  (reported as ``REVIEW`` -- a human must look at the resource),
* repeated ``###`` headings, headings missing from the Index and Index
  items without a heading,
* the same API listed twice in the section.

Keyword matching is only ever used to *raise a question*.  A move is
proposed only when a decisions file supplies the resource's actual
subject together with the source URL it was read from, so no entry is
reclassified solely from keywords and no link is ever removed.

Usage::

    python3 tools/course_checks/r02-t034.py --self-test
    python3 tools/course_checks/r02-t034.py [--readme PATH | --rev COMMIT]
        [--decisions work/r02-t034/decisions.json] [--json]

Standard library only; no network access.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue as cat  # noqa: E402

TASK = "r02-t034"
CATEGORY = "Jobs"
SELECTED = ["AI Dev Jobs", "AI Trainer Work", "Adzuna"]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / TASK

# Words that show an entry is about the Jobs subject.  Matching is on whole
# words, case-insensitive, over the API name and description.
SUBJECT_TERMS: Dict[str, List[str]] = {
    "Jobs": [
        "job", "jobs", "hiring", "hire", "career", "careers", "recruit",
        "recruiting", "recruitment", "employment", "employer", "employers",
        "salary", "salaries", "vacancy", "vacancies", "resume", "cv",
        "labor", "labour", "workforce", "freelance", "freelancer", "gig",
        "talent", "occupation", "occupations", "occupational", "internship",
        "internships", "applicant", "applicants", "payroll", "remote work",
        "job board", "work",
    ],
}


def _has_term(text: str, terms: List[str]) -> List[str]:
    found = []
    for t in terms:
        if re.search(r"(?<![\w-])" + re.escape(t) + r"(?![\w-])", text, re.I):
            found.append(t)
    return found


def check_headings(text: str) -> List[Dict[str, object]]:
    """Repeated category headings and Index/heading mismatches."""
    problems: List[Dict[str, object]] = []
    sections = cat.parse_sections(text)
    index = next((s for s in sections if s.title == "Index"), None)
    # Category headings are the '###' headings that follow the Index; the
    # promotional '###' headings above it are not categories.
    start = index.line if index is not None else 0
    cats = [s for s in sections if s.level == 3 and s.line > start]
    counts = Counter(s.title for s in cats)
    for title, n in counts.items():
        if n > 1:
            lines = [s.line for s in cats if s.title == title]
            problems.append({"kind": "repeated-heading", "heading": title, "lines": lines,
                             "message": f"heading '### {title}' appears {n} times (lines {lines})"})
    if index is not None:
        items = {}
        for no, line in index.lines:
            m = re.match(r"^\s*\*\s\[(.+?)\]\(#", line)
            if m:
                items[m.group(1)] = no
        titles = set(counts)
        for t in sorted(titles - set(items)):
            line = next(s.line for s in cats if s.title == t)
            problems.append({"kind": "missing-from-index", "heading": t, "lines": [line],
                             "message": f"heading '### {t}' (line {line}) is not in the Index"})
        for t in sorted(set(items) - titles):
            problems.append({"kind": "index-without-heading", "heading": t, "lines": [items[t]],
                             "message": f"Index item '{t}' (line {items[t]}) has no matching heading"})
    return problems


def load_decisions(path: Optional[Path]) -> List[Dict[str, str]]:
    if path is None or not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def validate_decision(d: Dict[str, str], headings: List[str]) -> List[str]:
    errs = []
    for key in ("name", "proposed_category", "subject", "source_url"):
        if not str(d.get(key, "")).strip():
            errs.append(f"decision is missing '{key}'")
    if d.get("source_url") and not re.match(r"^https?://", d["source_url"]):
        errs.append("source_url must be an http(s) URL")
    if d.get("proposed_category") and d["proposed_category"] not in headings:
        errs.append(f"proposed category '{d['proposed_category']}' is not an existing heading")
    return errs


def analyse(text: str, category: str = CATEGORY, selected: Optional[List[str]] = None,
            decisions: Optional[List[Dict[str, str]]] = None) -> Dict[str, object]:
    section = cat.find_section(text, category)
    headings = [s.title for s in cat.parse_sections(text) if s.level == 3]
    terms = SUBJECT_TERMS[category]
    by_name = {d.get("name"): d for d in (decisions or [])}

    entries = []
    for e in section.entries:
        hits = _has_term(f"{e.name} {e.description}", terms)
        row: Dict[str, object] = {"line": e.line, "name": e.name, "url": e.url,
                                  "description": e.description, "subject_terms": hits}
        decision = by_name.get(e.name)
        if decision is not None:
            errs = validate_decision(decision, headings)
            if errs:
                row["status"] = "REVIEW"
                row["decision_rejected"] = errs
            elif decision["proposed_category"] == category:
                row["status"] = "KEEP"
                row["evidence"] = {"subject": decision["subject"], "source_url": decision["source_url"]}
            else:
                row["status"] = "MOVE"
                row["proposal"] = {
                    "from": category, "to": decision["proposed_category"],
                    "subject": decision["subject"], "source_url": decision["source_url"],
                    "note": "move the row unchanged; do not delete the link",
                }
        else:
            row["status"] = "KEEP" if hits else "REVIEW"
            if not hits:
                row["reason"] = ("name and description show no Jobs subject term; open the "
                                 "resource and record its actual subject in the decisions file "
                                 "before proposing any move")
        entries.append(row)

    names = Counter(e.name for e in section.entries if e.name)
    duplicates = [{"name": n, "lines": [e.line for e in section.entries if e.name == n]}
                  for n, c in names.items() if c > 1]
    sel = []
    for name in selected or []:
        match = next((r for r in entries if r["name"] == name), None)
        sel.append(match or {"name": name, "status": "NOT-FOUND"})
    return {
        "task": TASK, "category": category, "heading_line": section.line,
        "entry_count": len(section.entries), "selected": sel,
        "review": [r for r in entries if r["status"] == "REVIEW"],
        "moves": [r for r in entries if r["status"] == "MOVE"],
        "duplicate_entries": duplicates,
        "heading_problems": check_headings(text),
        "entries": entries,
    }


def render(result: Dict[str, object]) -> str:
    out = [f"# {TASK}: category placement - {result['category']}", "",
           f"Section heading at line {result['heading_line']}, {result['entry_count']} entries.", "",
           "## Selected entries", ""]
    rows = []
    for r in result["selected"]:
        rows.append([r.get("line", "-"), r["name"], r["status"],
                     ", ".join(r.get("subject_terms", [])) or "-",
                     (r.get("evidence") or {}).get("source_url", r.get("url", "-"))])
    out.append(cat.markdown_table(["Line", "API", "Status", "Subject terms found", "Source"], rows))
    out += ["", "## Entries needing human review (keyword hint only - no move proposed)", ""]
    if result["review"]:
        out.append(cat.markdown_table(["Line", "API", "Description"],
                                      [[r["line"], r["name"], r["description"]] for r in result["review"]]))
    else:
        out.append("None.")
    out += ["", "## Proposed moves (evidence-backed)", ""]
    if result["moves"]:
        out.append(cat.markdown_table(
            ["Line", "API", "From", "To", "Actual subject", "Source"],
            [[m["line"], m["name"], m["proposal"]["from"], m["proposal"]["to"],
              m["proposal"]["subject"], m["proposal"]["source_url"]] for m in result["moves"]]))
    else:
        out.append("None.")
    out += ["", "## Heading problems", ""]
    out += [f"- {p['message']}" for p in result["heading_problems"]] or ["None."]
    out += ["", "## Repeated entries in the section", ""]
    out += [f"- {d['name']} at lines {d['lines']}" for d in result["duplicate_entries"]] or ["None."]
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------

def self_test() -> int:
    text = (FIXTURES / "misplaced.md").read_text(encoding="utf-8")
    decisions = json.loads((FIXTURES / "decisions.json").read_text(encoding="utf-8"))
    res = analyse(text, selected=SELECTED, decisions=decisions)
    status = {r["name"]: r for r in res["entries"]}
    checks = []

    def check(label: str, cond: bool) -> None:
        checks.append((label, bool(cond)))

    # 1. the deliberately misplaced fixture is identified
    check("misplaced weather API is moved with evidence",
          status["Open Weather Fixture"]["status"] == "MOVE"
          and status["Open Weather Fixture"]["proposal"]["to"] == "Weather")
    check("proposed move cites the resource's actual subject and a source URL",
          status["Open Weather Fixture"]["proposal"]["subject"].strip() != ""
          and status["Open Weather Fixture"]["proposal"]["source_url"].startswith("https://"))
    # 2. valid categories are kept
    for name in SELECTED + ["Arbeitnow", "Careerjet"]:
        check(f"valid Jobs entry kept: {name}", status[name]["status"] == "KEEP")
    # 3. keywords alone never cause a move
    check("off-topic entry with no decision is REVIEW, not MOVE",
          status["Mystery Data"]["status"] == "REVIEW" and "proposal" not in status["Mystery Data"])
    check("Jobs entry mentioning 'weather' is not reclassified by keyword",
          status["Meteorologist Jobs"]["status"] == "KEEP")
    check("decision without a source URL is rejected",
          status["Unsourced Fixture"]["status"] == "REVIEW"
          and status["Unsourced Fixture"].get("decision_rejected"))
    # 4. heading problems
    kinds = {(p["kind"], p["heading"]) for p in res["heading_problems"]}
    check("repeated '### Jobs' heading is flagged", ("repeated-heading", "Jobs") in kinds)
    check("heading missing from Index is flagged", ("missing-from-index", "Orphans") in kinds)
    check("Index item without heading is flagged", ("index-without-heading", "Ghost") in kinds)
    check("no false heading problem for Weather",
          not any(h == "Weather" for _, h in kinds))
    # 5. repeated entry
    check("entry listed twice is reported",
          any(d["name"] == "Careerjet" for d in res["duplicate_entries"]))
    # 6. nothing is ever removed
    check("no result removes a link", all("remove" not in json.dumps(r).lower()
                                          for r in res["entries"]))
    # 7. the real README still parses and the selected entries stay in Jobs
    try:
        real = analyse(cat.read_text(), selected=SELECTED)
        check("real README: selected entries are KEEP",
              all(r["status"] == "KEEP" for r in real["selected"]))
    except (OSError, KeyError) as exc:  # pragma: no cover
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
    p.add_argument("--rev", help="read README.md from this git revision (e.g. the pinned commit)")
    p.add_argument("--decisions", type=Path)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    res = analyse(cat.read_text(a.readme, a.rev), selected=SELECTED,
                  decisions=load_decisions(a.decisions))
    print(json.dumps(res, indent=2, ensure_ascii=False) if a.json else render(res), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
