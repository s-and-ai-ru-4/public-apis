#!/usr/bin/env python3
"""Check selected API category placement against documented subject matter."""

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
DECISIONS = ROOT / "work" / "R02-T043" / "inputs" / "category-decisions.json"
FIXTURES = ROOT / "work" / "R02-T043" / "fixtures"
TARGETS = ("Advice Slip", "Astro Agents", "AstroWay")
CHECKED_HEADINGS = ("Personality", "Science & Math")
ROW_RE = re.compile(r"^\| \[([^\]]+)\]\(([^)]+)\) \| (.*?) \|")


def parse_readme(lines):
    locations = {name: [] for name in TARGETS}
    headings = []
    category = None
    for line_number, line in enumerate(lines, start=1):
        match = re.match(r"^###\s+(.+?)\s*$", line)
        if match:
            category = match.group(1)
            headings.append((category, line_number))
            continue
        row = ROW_RE.match(line)
        if row and row.group(1) in locations:
            locations[row.group(1)].append({"line": line_number, "category": category, "url": row.group(2), "description": row.group(3)})
    return locations, headings


def evaluate(locations, headings, decisions):
    issues = []
    results = []
    for name in TARGETS:
        decision = decisions.get(name, {})
        rows = locations.get(name, [])
        expected = decision.get("after_category")
        if len(rows) != 1:
            issues.append(f"{name}: expected one README row, found {len(rows)}")
        observed = rows[0]["category"] if len(rows) == 1 else "Missing or repeated"
        line = rows[0]["line"] if len(rows) == 1 else "—"
        if len(rows) == 1 and observed != expected:
            issues.append(f"{name}: misplaced under {observed}; expected {expected}")
        results.append({"line": line, "name": name, "observed": observed, "expected": expected, "decision": decision.get("decision", "No manual decision recorded"), "source": decision.get("source", "")})
    for heading in CHECKED_HEADINGS:
        matches = [line for name, line in headings if name == heading]
        if len(matches) > 1:
            issues.append(f"Repeated heading {heading}: lines {', '.join(map(str, matches))}")
    return results, issues


def render(results, issues):
    lines = ["# R02-T043 category report", "", "| Source line | Entry | Current category | Expected category | Manual decision | Evidence |", "|---:|---|---|---|---|---|"]
    for item in results:
        lines.append(f"| {item['line']} | {item['name']} | {item['observed']} | {item['expected']} | {item['decision']} | {item['source']} |")
    lines.extend(["", "## Heading check", ""])
    lines.append("No repeated Personality or Science & Math headings found." if not any(issue.startswith("Repeated heading") for issue in issues) else "\n".join(issue for issue in issues if issue.startswith("Repeated heading")))
    lines.extend(["", "## Result", ""])
    lines.append("All selected entries match their evidence-based categories." if not issues else "\n".join(f"- {issue}" for issue in issues))
    return "\n".join(lines) + "\n"


def self_test():
    count = 0
    for path in sorted(FIXTURES.glob("*.json")):
        fixture = json.loads(path.read_text(encoding="utf-8"))
        results, issues = evaluate(fixture["locations"], fixture["headings"], fixture["decisions"])
        actual = render(results, issues)
        assert (not issues) == fixture["expected_valid"], f"{path.name}: issue state mismatch: {issues}"
        if fixture["expected_valid"]:
            assert actual == fixture["expected_report"], f"{path.name}: stable output changed"
        else:
            assert all(expected in "\n".join(issues) for expected in fixture["expected_issues"]), f"{path.name}: expected issue missing: {issues}"
        count += 1
    print(f"Self-test passed ({count} fixture cases).")


def main():
    locations, headings = parse_readme(README.read_text(encoding="utf-8").splitlines())
    decisions = json.loads(DECISIONS.read_text(encoding="utf-8"))
    results, issues = evaluate(locations, headings, decisions)
    report = render(results, issues)
    print(report, end="")
    return 1 if issues else 0


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            self_test()
        elif not sys.argv[1:]:
            sys.exit(main())
        else:
            print("Usage: python3 tools/course_checks/r02-t043.py [--self-test]", file=sys.stderr)
            sys.exit(2)
    except (AssertionError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
