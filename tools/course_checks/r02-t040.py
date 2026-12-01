#!/usr/bin/env python3
"""Build a stable, line-numbered maintenance report for assigned Patent rows."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
INPUT = ROOT / "work" / "R02-T040" / "inputs" / "maintenance-decisions.json"
FIXTURES = ROOT / "work" / "R02-T040" / "fixtures"
TARGETS = ("EPO", "PatentsView", "TIPO")
FIELDS = ("url", "description", "auth", "https", "cors")


def parse_row(line):
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    if len(cells) < 5 or not cells[0].startswith("[") or "](" not in cells[0]:
        return None
    link = cells[0]
    return {
        "name": link[1:].split("](", 1)[0].strip(),
        "url": link.split("](", 1)[1].rstrip(")"),
        "description": cells[1],
        "auth": cells[2].strip("`").strip(),
        "https": cells[3],
        "cors": cells[4],
    }


def rows_in_section(lines):
    start = next((i for i, line in enumerate(lines) if line.strip() == "### Patent"), None)
    if start is None:
        raise ValueError("Patent section not found")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("### ")), len(lines))
    rows = {}
    for n, line in enumerate(lines[start + 1:end], start=start + 2):
        row = parse_row(line)
        if row and row["name"] in TARGETS:
            rows[row["name"]] = (n, row)
    return rows


def render_report(rows, decisions):
    missing = [name for name in TARGETS if name not in rows or name not in decisions]
    if missing:
        raise ValueError("Missing assigned rows or decisions: " + ", ".join(missing))
    output = ["# R02-T040 maintenance report", "", "Observed facts are separated from recommendations. Line numbers refer to the checked README.", "", "| Line | Entry | Before | Proposed after | Observed facts | Manual decision | Sources |", "|---:|---|---|---|---|---|---|"]
    for name in TARGETS:
        line_number, before = rows[name]
        record = decisions[name]
        after = record["after"]
        baseline = record.get("before", before)
        for field in FIELDS:
            if not baseline.get(field) or not after.get(field):
                raise ValueError(f"{name}: incomplete {field} before/after")
        before_text = f"URL {baseline['url']}; {baseline['description']}; Auth {baseline['auth']}; HTTPS {baseline['https']}; CORS {baseline['cors']}"
        after_text = f"URL {after['url']}; {after['description']}; Auth {after['auth']}; HTTPS {after['https']}; CORS {after['cors']}"
        output.append(
            f"| {line_number} | {name} | {before_text} | {after_text} | "
            f"{record['facts']} | {record['decision']} | {'; '.join(record['sources'])} |"
        )
    return "\n".join(output) + "\n"


def self_test():
    count = 0
    for path in sorted(FIXTURES.glob("*.json")):
        fixture = json.loads(path.read_text(encoding="utf-8"))
        try:
            result = render_report(fixture["rows"], fixture["decisions"])
            valid = True
        except (ValueError, KeyError) as exc:
            result = str(exc)
            valid = False
        assert valid == fixture["expected_valid"], f"{path.name}: expected_valid mismatch"
        if fixture["expected_valid"]:
            assert result == fixture["expected_report"], f"{path.name}: report changed"
        else:
            assert fixture["expected_error"] in result, f"{path.name}: expected error missing"
        count += 1
    print(f"Self-test passed ({count} fixture cases).")


def main():
    lines = README.read_text(encoding="utf-8").splitlines()
    rows = rows_in_section(lines)
    decisions = json.loads(INPUT.read_text(encoding="utf-8"))
    report = render_report(rows, decisions)
    print(report, end="")
    return 0


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            self_test()
        elif not sys.argv[1:]:
            sys.exit(main())
        else:
            print("Usage: python3 tools/course_checks/r02-t040.py [--self-test]", file=sys.stderr)
            sys.exit(2)
    except (AssertionError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
