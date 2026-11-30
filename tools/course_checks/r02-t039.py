#!/usr/bin/env python3
"""Check access-audit completeness for assigned Books catalogue rows."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
FIXTURE_DIR = ROOT / "work" / "R02-T039" / "fixtures"
AUDIT_FILE = ROOT / "work" / "R02-T039" / "inputs" / "access-audit.json"
TARGETS = ("A Bíblia Digital", "Amanah Sunnah", "Bhagavad Gita")
REQUIRED_AUDIT = ("auth", "registration", "payment", "environment", "status", "source", "note")
VALID_STATES = {"verified", "unverified"}


def parse_row(line):
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    if len(cells) < 5:
        return None
    label = cells[0]
    if not label.startswith("[") or "](" not in label:
        return None
    name = label[1:].split("](", 1)[0]
    return {"name": name, "url": label.split("](", 1)[1].rstrip(")"), "description": cells[1], "auth_field": cells[2], "https": cells[3], "cors": cells[4]}


def validate_audit(item):
    missing = [field for field in REQUIRED_AUDIT if not str(item.get(field, "")).strip()]
    if item.get("status") and item["status"] not in VALID_STATES:
        missing.append("valid status")
    return missing


def read_targets(path=README):
    lines = path.read_text(encoding="utf-8").splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == "### Books")
    except StopIteration:
        raise ValueError("Books section not found")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("### ")), len(lines))
    found = {}
    for line_number, line in enumerate(lines[start + 1:end], start=start + 2):
        row = parse_row(line)
        if row and row["name"] in TARGETS:
            found[row["name"]] = (line_number, row)
    return found


def self_test():
    count = 0
    for fixture_path in sorted(FIXTURE_DIR.glob("*.json")):
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        for case in fixture["cases"]:
            row = parse_row(case["line"])
            audit = case["audit"]
            errors = (["README row did not parse"] if row is None else []) + validate_audit(audit)
            assert (not errors) == case["expected_valid"], f"{fixture_path.name}: {case['name']}: {errors}"
            count += 1
    print(f"Self-test passed ({count} fixture cases).")


def main():
    found = read_targets()
    audit = json.loads(AUDIT_FILE.read_text(encoding="utf-8"))
    problems = []
    for name in TARGETS:
        if name not in found:
            problems.append(f"Missing assigned entry: {name}")
            continue
        line_number, row = found[name]
        item = audit.get(name, {})
        errors = validate_audit(item)
        if errors:
            problems.append(f"Line {line_number} ({name}): missing or invalid audit fields: {', '.join(errors)}")
        print(f"Line {line_number}: {name} | Auth={row['auth_field']} | access={item.get('status', 'unverified')} | {item.get('note', 'No audit note available.')}")
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    print("All assigned Books entries have a complete, sourced access audit.")
    return 0


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            self_test()
        elif not sys.argv[1:]:
            sys.exit(main())
        else:
            print("Usage: python3 tools/course_checks/r02-t039.py [--self-test]", file=sys.stderr)
            sys.exit(2)
    except (AssertionError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
