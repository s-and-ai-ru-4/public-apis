#!/usr/bin/env python3
"""R02-T035 - Verify entry metadata: News [README.md].

1. Checks that each selected ``News`` entry has every field the catalogue
   stores (name, link, description, Auth, HTTPS, CORS) with an accepted
   value.  A missing or invalid field makes the check fail.
2. Compares the stored values with evidence recorded from official
   documentation (``work/r02-t035/evidence.json``) and writes an evidence
   table: source URL, catalogue value, observed value and proposed value.

Evidence rules
--------------
* A change is proposed only when the evidence row has a source URL, an
  observed value and ``"status": "confirmed"``.
* Conflicting or unverified evidence never produces a change.
* A failed request is not evidence: rows whose observation is a request
  failure cannot propose anything, and no link is ever removed -- a link
  can only be *replaced* by the documented new location.

Usage::

    python3 tools/course_checks/r02-t035.py --self-test
    python3 tools/course_checks/r02-t035.py [--readme PATH | --rev COMMIT]
        [--evidence work/r02-t035/evidence.json] [--json]

Standard library only; no network access.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue as cat  # noqa: E402

TASK = "r02-t035"
CATEGORY = "News"
SELECTED = ["Mediastack", "Associated Press", "Chronicling America"]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / TASK
DEFAULT_EVIDENCE = cat.REPO_ROOT / "work" / TASK / "evidence.json"
FAILURE_WORDS = re.compile(r"\b(timeout|timed out|enotfound|dns|refused|unreachable|request failed|5\d\d)\b", re.I)
STATUSES = ("confirmed", "conflicting", "unverified")


def field_problems(entry: cat.Entry) -> List[str]:
    """Missing/invalid required fields for one entry."""
    problems = list(entry.errors)
    for f in cat.FIELDS:
        if not getattr(entry, f):
            problems.append(f"required field '{f}' is missing")
    problems += cat.validate_values(entry)
    # de-duplicate, keep order
    seen, out = set(), []
    for p in problems:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def check_evidence_row(row: Dict[str, str]) -> List[str]:
    errs = []
    for key in ("name", "field", "source_url", "observed", "status"):
        if not str(row.get(key, "")).strip():
            errs.append(f"evidence row is missing '{key}'")
    if row.get("field") and row["field"] not in cat.FIELDS:
        errs.append(f"unknown field '{row['field']}'")
    if row.get("status") and row["status"] not in STATUSES:
        errs.append(f"status must be one of {STATUSES}")
    if row.get("source_url") and not re.match(r"^https?://", row["source_url"]):
        errs.append("source_url must be an http(s) URL")
    return errs


def decide(entry: cat.Entry, row: Dict[str, str]) -> Dict[str, str]:
    """Turn one evidence row into an evidence-table line."""
    current = getattr(entry, row.get("field", ""), "") if row.get("field") in cat.FIELDS else ""
    out = {"name": entry.name, "line": entry.line, "field": row.get("field", ""),
           "catalogue": current, "observed": row.get("observed", ""),
           "source_url": row.get("source_url", ""), "proposed": "", "decision": "",
           "note": row.get("note", "")}
    errs = check_evidence_row(row)
    if errs:
        out["decision"] = "rejected: " + "; ".join(errs)
        return out
    if FAILURE_WORDS.search(row["observed"]):
        out["decision"] = "no change: a failed request is not evidence"
        return out
    if row["status"] != "confirmed":
        out["decision"] = f"no change: evidence is {row['status']}"
        return out
    proposed = str(row.get("proposed", "")).strip()
    if not proposed or proposed == current:
        out["decision"] = "no change: catalogue matches documentation"
        out["proposed"] = current
        return out
    if row["field"] == "url" and not re.match(r"^https?://", proposed):
        out["decision"] = "rejected: a link may only be replaced by a documented URL, never removed"
        return out
    allowed = {"auth": cat.AUTH_VALUES, "https": cat.HTTPS_VALUES, "cors": cat.CORS_VALUES}
    if row["field"] in allowed and proposed not in allowed[row["field"]]:
        out["decision"] = (f"rejected: '{proposed}' is not an accepted {row['field']} value "
                           f"({', '.join(allowed[row['field']])})")
        return out
    if row["field"] == "description" and len(proposed) > cat.MAX_DESCRIPTION:
        out["decision"] = f"rejected: description longer than {cat.MAX_DESCRIPTION} characters"
        return out
    out["proposed"] = proposed
    out["decision"] = "CHANGE"
    return out


def analyse(text: str, evidence: List[Dict[str, str]], category: str = CATEGORY,
            selected: Optional[List[str]] = None) -> Dict[str, object]:
    section = cat.find_section(text, category)
    by_name = {e.name: e for e in section.entries if e.name}
    names = selected or [e.name for e in section.entries]
    entries, table = [], []
    for name in names:
        e = by_name.get(name)
        if e is None:
            entries.append({"name": name, "line": None, "problems": ["entry not found in section"]})
            continue
        entries.append({"name": name, "line": e.line, "problems": field_problems(e),
                        "fields": {f: getattr(e, f) for f in cat.FIELDS}})
        for row in evidence:
            if row.get("name") == name:
                table.append(decide(e, row))
    return {"task": TASK, "category": category, "entries": entries, "evidence_table": table,
            "changes": [t for t in table if t["decision"] == "CHANGE"],
            "ok": all(not x["problems"] for x in entries)}


def proposed_row(entry_fields: Dict[str, str], changes: List[Dict[str, str]]) -> str:
    f = dict(entry_fields)
    for c in changes:
        f[c["field"]] = c["proposed"]
    auth = f["auth"] if f["auth"] == "No" else f"`{f['auth']}`"
    return f"| [{f['name']}]({f['url']}) | {f['description']} | {auth} | {f['https']} | {f['cors']} |"


def render(res: Dict[str, object]) -> str:
    out = [f"# {TASK}: metadata verification - {res['category']}", "", "## Required fields", ""]
    out.append(cat.markdown_table(
        ["Line", "API", "Auth", "HTTPS", "CORS", "Field check"],
        [[e["line"], e["name"], *(e.get("fields", {}).get(k, "-") for k in ("auth", "https", "cors")),
          "OK" if not e["problems"] else "; ".join(e["problems"])] for e in res["entries"]]))
    out += ["", "## Evidence table", ""]
    out.append(cat.markdown_table(
        ["API", "Field", "Catalogue", "Observed (official docs)", "Proposed", "Decision", "Source URL"],
        [[t["name"], t["field"], t["catalogue"], t["observed"], t["proposed"] or "-",
          t["decision"], t["source_url"]] for t in res["evidence_table"]]))
    out += ["", "## Proposed rows", ""]
    for e in res["entries"]:
        ch = [c for c in res["changes"] if c["name"] == e["name"]]
        if ch and e.get("fields"):
            out += [f"Line {e['line']} ({e['name']}):", "", "```", proposed_row(e["fields"], ch), "```", ""]
    if not res["changes"]:
        out.append("No changes proposed.")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------

def self_test() -> int:
    text = (FIXTURES / "news.md").read_text(encoding="utf-8")
    evidence = json.loads((FIXTURES / "evidence.json").read_text(encoding="utf-8"))
    checks = []

    def check(label: str, cond: bool) -> None:
        checks.append((label, bool(cond)))

    res = analyse(text, evidence, selected=["Good News", "Missing Cors", "Empty Auth",
                                             "Bad Https", "Old Link"])
    probs = {e["name"]: e["problems"] for e in res["entries"]}
    check("complete entry passes the field check", probs["Good News"] == [])
    check("entry with a missing column fails", any("expected 5 columns" in p for p in probs["Missing Cors"]))
    check("entry with an empty Auth cell fails", any("'auth' is missing" in p for p in probs["Empty Auth"]))
    check("entry with an invalid HTTPS value fails", any("HTTPS" in p for p in probs["Bad Https"]))
    check("overall result is not ok when a field is missing", res["ok"] is False)

    table = {(t["name"], t["field"]): t for t in res["evidence_table"]}
    ch = table[("Old Link", "https")]
    check("real change lists source URL, observed and proposed values",
          ch["decision"] == "CHANGE" and ch["source_url"] and ch["observed"] and ch["proposed"] == "Yes")
    check("link change replaces the URL, never removes it",
          table[("Old Link", "url")]["decision"] == "CHANGE"
          and table[("Old Link", "url")]["proposed"].startswith("https://"))
    check("matching value gives no change", table[("Good News", "auth")]["decision"].startswith("no change"))
    check("conflicting evidence gives no change",
          table[("Good News", "https")]["decision"] == "no change: evidence is conflicting")
    check("failed request is not evidence (no link removal)",
          table[("Good News", "url")]["decision"] == "no change: a failed request is not evidence")
    check("evidence without a source URL is rejected",
          table[("Good News", "cors")]["decision"].startswith("rejected"))
    check("invalid proposed value is rejected",
          table[("Old Link", "cors")]["decision"].startswith("rejected"))
    rendered = render(res)
    check("rendered table has the evidence columns",
          "Source URL" in rendered and "Observed (official docs)" in rendered and "Proposed" in rendered)

    try:
        real = analyse(cat.read_text(), [], selected=SELECTED)
        check("real README: selected News entries have all required fields", real["ok"])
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
    p.add_argument("--rev")
    p.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    evidence = json.loads(a.evidence.read_text(encoding="utf-8")) if a.evidence.exists() else []
    res = analyse(cat.read_text(a.readme, a.rev), evidence, selected=SELECTED)
    print(json.dumps(res, indent=2, ensure_ascii=False) if a.json else render(res), end="")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
