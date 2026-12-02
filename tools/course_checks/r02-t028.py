#!/usr/bin/env python3
"""R02-T028: Table formatting, heading hierarchy, and ordering checker for ### News.

Validates Markdown table syntax, cell spacing, title/description/Auth/HTTPS/CORS
rules from CONTRIBUTING.md, heading hierarchy against ## Index, and alphabetical
ordering while preserving valid non-English UTF-8 text and Markdown links.
"""

from __future__ import annotations

import argparse
import json
import sys
import unittest
from pathlib import Path
from string import punctuation
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogue import (  # noqa: E402
    AUTH_VALUES,
    CORS_VALUES,
    HTTPS_VALUES,
    MAX_DESCRIPTION,
    Entry,
    parse_index_categories,
    parse_section,
    read_readme_text,
    select_entries,
)

TASK_ID = "R02-T028"
SECTION_NAME = "News"
SELECTED_ENTRIES = ["Mediastack", "Associated Press", "Chronicling America"]
FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r02-t028"
PUNCT_FORBIDDEN_END = punctuation.replace("(", "").replace(")", "")


def validate_heading_hierarchy(text: str, section_title: str) -> List[Dict[str, Any]]:
    """Verify ## Index entry and ### Section uniqueness and placement."""
    errors: List[Dict[str, Any]] = []
    lines = text.splitlines()
    index_line: Optional[int] = None
    section_lines: List[int] = []

    for idx, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if stripped == "## Index":
            index_line = idx
        elif stripped == f"### {section_title}":
            section_lines.append(idx)

    index_items = {title: ln for ln, title, _ in parse_index_categories(text)}
    if index_line is None:
        errors.append({"line": 1, "kind": "HEADING", "message": "Missing '## Index' heading"})
    elif section_title not in index_items:
        errors.append(
            {
                "line": index_line,
                "kind": "HEADING",
                "message": f"Category {section_title!r} missing from ## Index",
            }
        )

    if not section_lines:
        errors.append(
            {
                "line": 1,
                "kind": "HEADING",
                "message": f"Missing '### {section_title}' heading",
            }
        )
    elif len(section_lines) > 1:
        for dup_ln in section_lines[1:]:
            errors.append(
                {
                    "line": dup_ln,
                    "kind": "HEADING",
                    "message": f"Repeated '### {section_title}' heading",
                }
            )
    elif index_line is not None and section_lines[0] <= index_line:
        errors.append(
            {
                "line": section_lines[0],
                "kind": "HEADING",
                "message": f"'### {section_title}' appears before '## Index'",
            }
        )
    return errors


def validate_entry_formatting(entry: Entry) -> List[Dict[str, Any]]:
    """Validate one table entry row against CONTRIBUTING.md formatting rules."""
    issues: List[Dict[str, Any]] = []
    for err in entry.parse_errors:
        issues.append({"line": entry.line, "kind": "SYNTAX", "message": err})
    if len(entry.cells) != 5:
        return issues

    for idx, cell in enumerate(entry.cells):
        lead = len(cell) - len(cell.lstrip(" "))
        trail = len(cell) - len(cell.rstrip(" "))
        if lead != 1 or trail != 1:
            issues.append(
                {
                    "line": entry.line,
                    "kind": "SPACING",
                    "message": f"Column {idx + 1} must be padded with exactly 1 space on each side",
                }
            )

    if entry.name.upper().endswith(" API"):
        issues.append(
            {
                "line": entry.line,
                "kind": "TITLE",
                "message": "API title must not end with ' API'",
            }
        )

    desc = entry.description
    if not desc:
        issues.append({"line": entry.line, "kind": "DESCRIPTION", "message": "Empty description"})
    else:
        first = desc[0]
        if first.isalpha() and first.islower():
            issues.append(
                {
                    "line": entry.line,
                    "kind": "DESCRIPTION",
                    "message": "First character of description must be capitalized",
                }
            )
        if desc[-1] in PUNCT_FORBIDDEN_END:
            issues.append(
                {
                    "line": entry.line,
                    "kind": "DESCRIPTION",
                    "message": f"Description must not end with punctuation {desc[-1]!r}",
                }
            )
        if len(desc) > MAX_DESCRIPTION:
            issues.append(
                {
                    "line": entry.line,
                    "kind": "DESCRIPTION",
                    "message": f"Description length {len(desc)} exceeds {MAX_DESCRIPTION} chars",
                }
            )

    raw_auth = entry.cells[2].strip()
    if raw_auth != "No" and not (raw_auth.startswith("`") and raw_auth.endswith("`")):
        issues.append(
            {
                "line": entry.line,
                "kind": "AUTH",
                "message": "Non-'No' Auth value must be enclosed in backticks",
            }
        )
    if entry.auth not in AUTH_VALUES:
        issues.append(
            {
                "line": entry.line,
                "kind": "AUTH",
                "message": f"Invalid Auth value {raw_auth!r}",
            }
        )

    if entry.https not in HTTPS_VALUES:
        issues.append(
            {
                "line": entry.line,
                "kind": "HTTPS",
                "message": f"Invalid HTTPS value {entry.https!r}",
            }
        )

    if entry.cors not in CORS_VALUES:
        issues.append(
            {
                "line": entry.line,
                "kind": "CORS",
                "message": f"Invalid CORS value {entry.cors!r}",
            }
        )

    return issues


def check_alphabetical_ordering(entries: List[Entry]) -> Dict[str, Any]:
    """Check case-insensitive alphabetical ordering and compute a lossless reorder."""
    violations: List[Dict[str, Any]] = []
    valid_entries = [e for e in entries if e.name]
    sorted_entries = sorted(valid_entries, key=lambda e: e.name.upper())

    for prev, curr in zip(valid_entries, valid_entries[1:]):
        if curr.name.upper() < prev.name.upper():
            violations.append(
                {
                    "line": prev.line,
                    "kind": "ORDER",
                    "entry": prev.name,
                    "next_line": curr.line,
                    "next_entry": curr.name,
                    "message": (
                        f"{prev.name!r} (L{prev.line}) appears before "
                        f"{curr.name!r} (L{curr.line}) out of alphabetical order"
                    ),
                }
            )

    proposed_lines = [e.raw for e in sorted_entries]
    return {
        "in_order": [e.name.upper() for e in valid_entries] == [e.name.upper() for e in sorted_entries],
        "violations": violations,
        "proposed_sorted_titles": [e.name for e in sorted_entries],
        "proposed_sorted_rows": proposed_lines,
    }


def validate_section_text(text: str, section_title: str = SECTION_NAME) -> Dict[str, Any]:
    """Validate heading hierarchy, table syntax, formatting, and ordering."""
    heading_errors = validate_heading_hierarchy(text, section_title)
    section = parse_section(text, section_title)

    table_errors: List[Dict[str, Any]] = []
    if section.header_line is None:
        table_errors.append(
            {"line": section.line, "kind": "HEADER", "message": "Missing Markdown table header row"}
        )
    if section.separator_line is None:
        table_errors.append(
            {"line": section.line, "kind": "HEADER", "message": "Missing Markdown table separator row"}
        )
    if len(section.entries) < 3:
        table_errors.append(
            {
                "line": section.line,
                "kind": "MIN_ENTRIES",
                "message": f"Section has {len(section.entries)} entries (minimum 3)",
            }
        )

    for entry in section.entries:
        table_errors.extend(validate_entry_formatting(entry))

    ordering = check_alphabetical_ordering(section.entries)
    all_errors = heading_errors + table_errors + ordering["violations"]

    return {
        "section": section.title,
        "section_line": section.line,
        "entry_count": len(section.entries),
        "valid": len(all_errors) == 0,
        "heading_errors": heading_errors,
        "formatting_errors": table_errors,
        "ordering": ordering,
    }


def inspect_readme(
    readme: Optional[Path] = None,
    rev: Optional[str] = None,
) -> Dict[str, Any]:
    """Inspect ### News in README.md and report selected entries plus ordering findings."""
    text = read_readme_text(readme=readme, rev=rev)
    report = validate_section_text(text, SECTION_NAME)
    section = parse_section(text, SECTION_NAME)
    selected = select_entries(section, SELECTED_ENTRIES)

    selected_summary = []
    for entry in selected:
        selected_summary.append(
            {
                "line": entry.line,
                "name": entry.name,
                "url": entry.url,
                "auth": entry.auth,
                "https": entry.https,
                "cors": entry.cors,
                "description_length": len(entry.description),
                "row_formatting_errors": validate_entry_formatting(entry),
            }
        )

    report["task"] = TASK_ID
    report["source_rev"] = rev or "working-tree"
    report["selected_entries"] = selected_summary
    return report


class SelfTestSuite(unittest.TestCase):
    def test_valid_non_english_fixture_passes_and_preserves_links(self) -> None:
        text = (FIXTURE_DIR / "valid_non_english.md").read_text(encoding="utf-8")
        res = validate_section_text(text, SECTION_NAME)
        self.assertTrue(res["valid"], msg=res)
        self.assertIn("日本語ニュース", res["ordering"]["proposed_sorted_titles"])
        self.assertIn("Le Monde Édition", res["ordering"]["proposed_sorted_titles"])
        self.assertTrue(
            any("https://example.fr/api/monde?lang=fr#docs" in r for r in res["ordering"]["proposed_sorted_rows"])
        )

    def test_malformed_fixture_rejected_with_exact_source_lines(self) -> None:
        text = (FIXTURE_DIR / "malformed.md").read_text(encoding="utf-8")
        res = validate_section_text(text, SECTION_NAME)
        self.assertFalse(res["valid"])
        error_lines = {err["line"] for err in res["formatting_errors"]}
        self.assertEqual(error_lines, {9, 10, 11})

    def test_unordered_fixture_detects_mediastack_and_proposes_documented_order(self) -> None:
        text = (FIXTURE_DIR / "unordered.md").read_text(encoding="utf-8")
        res = validate_section_text(text, SECTION_NAME)
        self.assertFalse(res["valid"])
        self.assertFalse(res["ordering"]["in_order"])
        self.assertEqual(res["ordering"]["violations"][0]["line"], 8)
        self.assertEqual(
            res["ordering"]["proposed_sorted_titles"],
            [
                "Associated Press",
                "Chronicling America",
                "MarketAux",
                "Mediastack",
                "New York Times",
            ],
        )

    def test_real_readme_news_retains_selected_lines_and_reports_mediastack_order(self) -> None:
        readme_path = Path(__file__).resolve().parents[2] / "README.md"
        if not readme_path.exists():
            self.skipTest("Repository README.md not present")
        report = inspect_readme(readme=readme_path)
        self.assertEqual([e["name"] for e in report["selected_entries"]], SELECTED_ENTRIES)
        for item in report["selected_entries"]:
            self.assertEqual(item["row_formatting_errors"], [])
        self.assertFalse(report["ordering"]["in_order"])
        self.assertEqual(report["ordering"]["violations"][0]["entry"], "Mediastack")


def run_self_test() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SelfTestSuite)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="R02-T028 Formatting and ordering checker")
    parser.add_argument("--self-test", action="store_true", help="Run offline unit tests")
    parser.add_argument("--readme", type=Path, default=None, help="Path to README.md")
    parser.add_argument("--rev", type=str, default=None, help="Git revision to read README.md from")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    report = inspect_readme(readme=args.readme, rev=args.rev)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(
            f"{TASK_ID} — ### {report['section']} (line {report['section_line']}, "
            f"{report['entry_count']} entries, valid={report['valid']})"
        )
        for item in report["selected_entries"]:
            print(
                f"  L{item['line']} {item['name']}: row_errors={len(item['row_formatting_errors'])}"
            )
        for v in report["ordering"]["violations"]:
            print(f"  ORDER L{v['line']}: {v['message']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
