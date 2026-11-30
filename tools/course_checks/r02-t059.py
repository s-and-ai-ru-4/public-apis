#!/usr/bin/env python3
"""
R02-T059 Structured Entry Parser for the Tracking section of README.md.
Student: Abhay Soni (2601010006)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional

TARGET_SECTION = "Tracking"

SELECTED_ENTRIES = {
    "Aftership": "https://developers.aftership.com/reference/quick-start",
    "Correios": "https://cws.correios.com.br/ajuda",
    "Mapbox": "https://docs.mapbox.com/api/",
}

ROW_PATTERN = re.compile(
    r"^\|\s*\[(?P<display_name>[^\]]+)\]\((?P<url>[^)]+)\)\s*\|\s*"
    r"(?P<description>[^|]+?)\s*\|\s*"
    r"(?P<auth>[^|]+?)\s*\|\s*"
    r"(?P<https>[^|]+?)\s*\|\s*"
    r"(?P<cors>[^|]+?)\s*\|$"
)


@dataclass
class ParsedEntry:
    line_number: int
    category: str
    display_name: str
    url: str
    description: str
    auth: str
    https: str
    cors: str
    status: str
    issues: List[str]


def parse_section_entries(
    markdown_text: str,
    section_name: str = TARGET_SECTION,
    target_names: Optional[List[str]] = None,
) -> List[ParsedEntry]:
    """Parse table rows in `### <section_name>`, ignoring fenced code blocks and preserving line numbers."""
    lines = markdown_text.splitlines()
    in_section = False
    in_fence = False
    fence_marker = ""
    parsed: List[ParsedEntry] = []

    for line_no, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()

        if stripped.startswith("```") or stripped.startswith("~~~"):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue

        if in_fence:
            continue

        if stripped.startswith("### "):
            header = stripped[4:].strip()
            if header == section_name:
                in_section = True
                continue
            elif in_section:
                break

        if not in_section or not stripped.startswith("|"):
            continue

        if stripped.startswith("| API ") or set(stripped.replace("|", "").replace(":", "").replace("-", "").strip()) == set():
            continue

        match = ROW_PATTERN.match(stripped)
        if not match:
            parsed.append(
                ParsedEntry(
                    line_number=line_no,
                    category=section_name,
                    display_name="<malformed>",
                    url="",
                    description="",
                    auth="",
                    https="",
                    cors="",
                    status="FAIL",
                    issues=["Malformed table row"],
                )
            )
            continue

        name = match.group("display_name").strip()
        if target_names and name not in target_names:
            continue

        url = match.group("url").strip()
        desc = match.group("description").strip()
        auth = match.group("auth").strip()
        https = match.group("https").strip()
        cors = match.group("cors").strip()

        issues: List[str] = []
        if not url.startswith(("http://", "https://")):
            issues.append(f"Invalid URL scheme in '{url}'")
        if name in SELECTED_ENTRIES and url != SELECTED_ENTRIES[name]:
            issues.append(f"URL mismatch for {name}: found '{url}', expected '{SELECTED_ENTRIES[name]}'")

        parsed.append(
            ParsedEntry(
                line_number=line_no,
                category=section_name,
                display_name=name,
                url=url,
                description=desc,
                auth=auth,
                https=https,
                cors=cors,
                status="FAIL" if issues else "PASS",
                issues=issues,
            )
        )

    return parsed


def run_self_test() -> int:
    fixture_dir = Path(__file__).parent / "fixtures" / "r02-t059"
    valid_fixture = fixture_dir / "valid_tracking.md"
    invalid_fixture = fixture_dir / "invalid_tracking.md"

    assert valid_fixture.exists(), f"Missing fixture: {valid_fixture}"
    assert invalid_fixture.exists(), f"Missing fixture: {invalid_fixture}"

    valid_entries = parse_section_entries(valid_fixture.read_text(encoding="utf-8"), section_name="Tracking")
    names = [e.display_name for e in valid_entries]
    assert "FakeFencedAPI" not in names, "Fenced-code fake link was not ignored!"
    assert len(valid_entries) == 4, f"Expected 4 real entries, got {len(valid_entries)}: {names}"

    by_name = {e.display_name: e for e in valid_entries}
    assert by_name["Aftership"].line_number == 9, f"Expected line 9 for Aftership, got {by_name['Aftership'].line_number}"
    assert by_name["Correios"].line_number == 10, f"Expected line 10 for Correios, got {by_name['Correios'].line_number}"
    assert by_name["Mapbox"].line_number == 11, f"Expected line 11 for Mapbox, got {by_name['Mapbox'].line_number}"
    assert by_name["FragmentSample"].url == "[https://example.com/docs/api#tracking-v2](https://example.com/docs/api#tracking-v2)", (
        f"URL fragment not preserved: {by_name['FragmentSample'].url}"
    )
    assert all(e.category == "Tracking" and e.status == "PASS" for e in valid_entries)

    invalid_entries = parse_section_entries(invalid_fixture.read_text(encoding="utf-8"), section_name="Tracking")
    assert any(e.status == "FAIL" for e in invalid_entries), "Expected invalid fixture to report FAIL"

    print("PASS: Offline self-tests succeeded (fenced link ignored, URL fragment preserved, source line numbers mapped).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="R02-T059 Tracking entries parser")
    parser.add_argument("readme", nargs="?", type=Path, default=Path("README.md"), help="Path to README.md")
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture self-tests")
    parser.add_argument("--all-in-section", action="store_true", help="Parse all rows in Tracking")
    args = parser.parse_args()

    if args.self_test:
        try:
            return run_self_test()
        except AssertionError as err:
            print(f"FAIL: {err}", file=sys.stderr)
            return 1

    if not args.readme.exists():
        print(f"Error: {args.readme} not found.", file=sys.stderr)
        return 2

    targets = None if args.all_in_section else list(SELECTED_ENTRIES.keys())
    results = parse_section_entries(args.readme.read_text(encoding="utf-8"), target_names=targets)

    print(json.dumps([asdict(r) for r in results], indent=2))
    if len(results) != len(SELECTED_ENTRIES) and not args.all_in_section:
        return 1
    return 1 if any(r.status == "FAIL" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
