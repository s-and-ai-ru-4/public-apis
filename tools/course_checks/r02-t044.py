#!/usr/bin/env python3
"""Check required metadata for the assigned Cryptocurrency README entries."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
FIXTURE_DIR = ROOT / "work" / "R02-T044" / "fixtures"
TARGETS = ("Coinlayer", "0x", "1inch")
ALLOWED_AUTH = {"No", "apiKey", "OAuth", "X-Mashape-Key", "User-Agent"}
ALLOWED_HTTPS = {"Yes", "No"}
ALLOWED_CORS = {"Yes", "No", "Unknown"}


def parse_row(line):
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    if len(cells) < 5:
        return None
    name_cell = cells[0]
    name = name_cell.split("](", 1)[0].lstrip("[") if name_cell.startswith("[") else name_cell
    return {
        "name": name,
        "url": name_cell.split("](", 1)[1].rstrip(")") if "](" in name_cell else "",
        "description": cells[1],
        "auth": cells[2].strip("`").strip(),
        "https": cells[3],
        "cors": cells[4],
    }


def validate_row(row):
    missing = [key for key in ("name", "url", "description", "auth", "https", "cors") if not row.get(key)]
    if row.get("auth") and row["auth"] not in ALLOWED_AUTH:
        missing.append("valid auth value")
    if row.get("https") and row["https"] not in ALLOWED_HTTPS:
        missing.append("valid HTTPS value")
    if row.get("cors") and row["cors"] not in ALLOWED_CORS:
        missing.append("valid CORS value")
    return missing


def read_targets(path=README):
    lines = path.read_text(encoding="utf-8").splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == "### Cryptocurrency")
    except StopIteration:
        raise ValueError("Cryptocurrency section not found")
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
            errors = ["row did not parse"] if row is None else validate_row(row)
            should_pass = case["expected_valid"]
            assert (not errors) == should_pass, f"{fixture_path.name}: {case['name']}: {errors}"
            count += 1
    print(f"Self-test passed ({count} fixture cases).")


def main():
    found = read_targets()
    problems = []
    for name in TARGETS:
        if name not in found:
            problems.append(f"Missing assigned entry: {name}")
            continue
        line_number, row = found[name]
        errors = validate_row(row)
        if errors:
            problems.append(f"Line {line_number} ({name}): missing or invalid {', '.join(errors)}")
        print(f"Checked line {line_number}: {name} | Auth={row['auth']} | HTTPS={row['https']} | CORS={row['cors']}")
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    print("All assigned entries have the required metadata fields.")
    return 0


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            self_test()
        elif not sys.argv[1:]:
            sys.exit(main())
        else:
            print("Usage: python3 tools/course_checks/r02-t044.py [--self-test]", file=sys.stderr)
            sys.exit(2)
    except (AssertionError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
