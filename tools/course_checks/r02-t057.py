#!/usr/bin/env python3
"""
Checker for R02-T057: Machine Learning section formatting & ordering in README.md.
Assigned entries:
  - AI Economics Tools: https://piszczek.pl/tools/api
  - AI For Thai: https://aiforthai.in.th/index.php
  - AI Stupid Level: https://aistupidlevel.info/api-docs
"""

import argparse
import re
import sys
from pathlib import Path

TARGET_SECTION = "### Machine Learning"
EXPECTED_HEADER = ["API", "Description", "Auth", "HTTPS", "CORS"]

ALLOWED_AUTH = {"`apiKey`", "`OAuth`", "`X-Mashape-Key`", "`User-Agent`", "No"}
ALLOWED_HTTPS = {"Yes", "No"}
ALLOWED_CORS = {"Yes", "No", "Unknown"}

ASSIGNED_ENTRIES = {
    "AI Economics Tools": "https://piszczek.pl/tools/api",
    "AI For Thai": "https://aiforthai.in.th/index.php",
    "AI Stupid Level": "https://aistupidlevel.info/api-docs",
}

LINK_PATTERN = re.compile(r"^\[([^\]]+)\]\((https?://[^\s)]+)\)$")
SEP_CELL_PATTERN = re.compile(r"^-{3,}$")


def split_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def validate_markdown(text: str, check_assigned: bool = True) -> dict:
    lines = text.splitlines()
    errors: list[dict] = []
    entries: list[dict] = []

    section_start = None
    for idx, line in enumerate(lines, start=1):
        if line.strip() == TARGET_SECTION:
            section_start = idx
            break

    if section_start is None:
        errors.append({"line": 1, "message": f"Missing section heading '{TARGET_SECTION}'."})
        return {"ok": False, "errors": errors, "entries": entries, "assigned_ok": False}

    section_lines: list[tuple[int, str]] = []
    for idx in range(section_start + 1, len(lines) + 1):
        raw = lines[idx - 1]
        if raw.startswith("#") or raw.strip().startswith("**["):
            break
        if raw.strip():
            section_lines.append((idx, raw))

    if len(section_lines) < 3:
        errors.append({
            "line": section_start,
            "message": "Section must contain header row, separator row, and at least one entry.",
        })
        return {"ok": False, "errors": errors, "entries": entries, "assigned_ok": False}

    hdr_line_no, hdr_raw = section_lines[0]
    if split_row(hdr_raw) != EXPECTED_HEADER:
        errors.append({
            "line": hdr_line_no,
            "message": f"Invalid table header. Expected {' | '.join(EXPECTED_HEADER)}.",
        })

    sep_line_no, sep_raw = section_lines[1]
    sep_cols = split_row(sep_raw)
    if len(sep_cols) != 5 or not all(SEP_CELL_PATTERN.match(c) for c in sep_cols):
        errors.append({
            "line": sep_line_no,
            "message": "Invalid table separator. Expected 5 dashed columns.",
        })

    prev_title = None
    prev_line_no = None
    seen_assigned: dict[str, str] = {}
    assigned_errors: list[dict] = []

    for line_no, raw in section_lines[2:]:
        cols = split_row(raw)
        if len(cols) != 5:
            errors.append({
                "line": line_no,
                "message": f"Expected 5 columns, found {len(cols)}.",
            })
            continue

        api_col, desc_col, auth_col, https_col, cors_col = cols
        match = LINK_PATTERN.match(api_col)
        if not match:
            errors.append({
                "line": line_no,
                "message": f"API column must be a valid Markdown link [Title](URL), got: {api_col}",
            })
            continue

        title, url = match.group(1), match.group(2)
        row_errors: list[dict] = []

        if not desc_col or desc_col.endswith("."):
            row_errors.append({
                "line": line_no,
                "message": f"Description for '{title}' must be non-empty and not end with a period.",
            })

        if auth_col not in ALLOWED_AUTH:
            row_errors.append({
                "line": line_no,
                "message": f"Invalid Auth value '{auth_col}' for '{title}'.",
            })

        if https_col not in ALLOWED_HTTPS:
            row_errors.append({
                "line": line_no,
                "message": f"Invalid HTTPS value '{https_col}' for '{title}'.",
            })

        if cors_col not in ALLOWED_CORS:
            row_errors.append({
                "line": line_no,
                "message": f"Invalid CORS value '{cors_col}' for '{title}'.",
            })

        if prev_title is not None and title.lower() < prev_title.lower():
            row_errors.append({
                "line": line_no,
                "message": f"Out of alphabetical order: '{title}' should appear before '{prev_title}' (line {prev_line_no}).",
            })

        prev_title = title
        prev_line_no = line_no
        errors.extend(row_errors)

        if title in ASSIGNED_ENTRIES:
            seen_assigned[title] = url
            assigned_errors.extend(row_errors)
            if url != ASSIGNED_ENTRIES[title]:
                err = {
                    "line": line_no,
                    "message": f"URL mismatch for '{title}': expected {ASSIGNED_ENTRIES[title]}, got {url}.",
                }
                errors.append(err)
                assigned_errors.append(err)

        entries.append({
            "line": line_no,
            "title": title,
            "url": url,
            "auth": auth_col,
            "https": https_col,
            "cors": cors_col,
        })

    if check_assigned:
        for req_title in ASSIGNED_ENTRIES:
            if req_title not in seen_assigned:
                err = {
                    "line": section_start,
                    "message": f"Assigned entry '{req_title}' not found in {TARGET_SECTION}.",
                }
                errors.append(err)
                assigned_errors.append(err)

    return {
        "ok": len(errors) == 0,
        "assigned_ok": len(assigned_errors) == 0,
        "errors": errors,
        "assigned_errors": assigned_errors,
        "entries": entries,
    }


def run_self_test() -> int:
    base_dir = Path(__file__).resolve().parent / "fixtures" / "r02-t057"
    valid_res = validate_markdown((base_dir / "valid_ml.md").read_text(encoding="utf-8"), check_assigned=True)
    if not valid_res["ok"] or len(valid_res["entries"]) != 3:
        print(f"FAIL: valid_ml.md failed unexpectedly: {valid_res['errors']}", file=sys.stderr)
        return 1

    malformed_res = validate_markdown((base_dir / "malformed_ml.md").read_text(encoding="utf-8"), check_assigned=True)
    if malformed_res["ok"]:
        print("FAIL: malformed_ml.md passed unexpectedly.", file=sys.stderr)
        return 1

    error_lines = {err["line"] for err in malformed_res["errors"]}
    if 5 not in error_lines or 6 not in error_lines:
        print(f"FAIL: expected source line numbers 5 and 6 in errors, got {malformed_res['errors']}", file=sys.stderr)
        return 1

    print("PASS: Offline self-tests succeeded (valid fixture preserved & malformed fixture rejected with line numbers 5, 6).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Machine Learning section in README.md (R02-T057).")
    parser.add_argument("target", nargs="?", default="README.md", help="Path to Markdown file to validate.")
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture self-tests.")
    parser.add_argument("--strict-section", action="store_true", help="Fail if any non-assigned entry in the section has an error.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    target_path = Path(args.target)
    if not target_path.exists():
        print(f"Error: File not found: {target_path}", file=sys.stderr)
        return 2

    result = validate_markdown(target_path.read_text(encoding="utf-8"), check_assigned=True)
    for err in result["errors"]:
        print(f"{target_path}:{err['line']}: NOTICE: {err['message']}")

    if args.strict_section and not result["ok"]:
        return 1

    if result["assigned_ok"]:
        print(f"OK: All 3 assigned entries in {target_path} passed formatting & alphabetical ordering checks.")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
