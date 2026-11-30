#!/usr/bin/env python3
"""
R02-T060 Scoped Maintenance Pass Report for the Anime section of README.md.
Student: Abhay Soni (2601010006)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional

TARGET_SECTION = "Anime"

SELECTED_ENTRIES: Dict[str, str] = {
    "AniAPI": "https://aniapi.com/docs/",
    "AniDB": "https://wiki.anidb.net/HTTP_API_Definition",
    "AniList": "https://github.com/AniList/ApiV2-GraphQL-Docs",
}

MANUAL_DECISIONS: Dict[str, Dict[str, str]] = {
    "AniAPI": {
        "decision": "KEEP_WITH_NOTE",
        "recommendation": "Retain entry; do not remove solely due to transient automated HTTP failure without multi-run confirmation.",
    },
    "AniDB": {
        "decision": "KEEP",
        "recommendation": "Retain entry; HTTP API documentation on AniDB wiki is canonical and matches table metadata.",
    },
    "AniList": {
        "decision": "KEEP",
        "recommendation": "Retain entry; official GraphQL API v2 docs repository is active and matches table metadata.",
    },
}

ROW_PATTERN = re.compile(
    r"^\|\s*\[(?P<display_name>[^\]]+)\]\((?P<url>[^)]+)\)\s*\|\s*"
    r"(?P<description>[^|]+?)\s*\|\s*"
    r"(?P<auth>[^|]+?)\s*\|\s*"
    r"(?P<https>[^|]+?)\s*\|\s*"
    r"(?P<cors>[^|]+?)\s*\|$"
)


@dataclass
class MaintenanceRecord:
    line_number: int
    category: str
    api_name: str
    observed_facts: Dict[str, str]
    before_metadata: Dict[str, str]
    after_metadata: Dict[str, str]
    manual_decision: str
    recommendation: str
    status: str
    issues: List[str]


def generate_maintenance_report(
    markdown_text: str,
    section_name: str = TARGET_SECTION,
    target_names: Optional[List[str]] = None,
) -> List[MaintenanceRecord]:
    """Generate a deterministic scoped maintenance report for `### <section_name>`."""
    lines = markdown_text.splitlines()
    in_section = False
    in_fence = False
    fence_marker = ""
    records: List[MaintenanceRecord] = []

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
            records.append(
                MaintenanceRecord(
                    line_number=line_no,
                    category=section_name,
                    api_name="<malformed>",
                    observed_facts={"raw_row": stripped},
                    before_metadata={},
                    after_metadata={},
                    manual_decision="FIX_SCHEMA",
                    recommendation="Repair malformed 5-column Markdown table row.",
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
        if https not in ("Yes", "No"):
            issues.append(f"Invalid HTTPS value '{https}'")
        if cors not in ("Yes", "No", "Unknown"):
            issues.append(f"Invalid CORS value '{cors}'")
        if name in SELECTED_ENTRIES and url != SELECTED_ENTRIES[name]:
            issues.append(f"URL mismatch for {name}: found '{url}', expected '{SELECTED_ENTRIES[name]}'")

        meta = {
            "url": url,
            "description": desc,
            "auth": auth,
            "https": https,
            "cors": cors,
        }
        decision_info = MANUAL_DECISIONS.get(
            name,
            {
                "decision": "REVIEW",
                "recommendation": "Verify documentation and metadata manually before any edit.",
            },
        )

        records.append(
            MaintenanceRecord(
                line_number=line_no,
                category=section_name,
                api_name=name,
                observed_facts={
                    "source_line": str(line_no),
                    "link_present": "true",
                    "url_scheme": url.split("://")[0] if "://" in url else "invalid",
                    "schema_valid": "true" if not issues else "false",
                },
                before_metadata=dict(meta),
                after_metadata=dict(meta),
                manual_decision=decision_info["decision"],
                recommendation=decision_info["recommendation"],
                status="FAIL" if issues else "PASS",
                issues=issues,
            )
        )

    return records


def run_self_test() -> int:
    fixture_dir = Path(__file__).parent / "fixtures" / "r02-t060"
    valid_fixture = fixture_dir / "valid_anime.md"
    invalid_fixture = fixture_dir / "invalid_anime.md"

    assert valid_fixture.exists(), f"Missing fixture: {valid_fixture}"
    assert invalid_fixture.exists(), f"Missing fixture: {invalid_fixture}"

    text = valid_fixture.read_text(encoding="utf-8")
    run1 = generate_maintenance_report(text, section_name="Anime", target_names=list(SELECTED_ENTRIES.keys()))
    run2 = generate_maintenance_report(text, section_name="Anime", target_names=list(SELECTED_ENTRIES.keys()))

    assert [asdict(r) for r in run1] == [asdict(r) for r in run2], "Output is not deterministic across repeated runs!"
    assert len(run1) == 3, f"Expected 3 entries, got {len(run1)}"

    by_name = {r.api_name: r for r in run1}
    assert by_name["AniAPI"].line_number == 5, f"Expected line 5 for AniAPI, got {by_name['AniAPI'].line_number}"
    assert by_name["AniDB"].line_number == 6, f"Expected line 6 for AniDB, got {by_name['AniDB'].line_number}"
    assert by_name["AniList"].line_number == 7, f"Expected line 7 for AniList, got {by_name['AniList'].line_number}"
    assert all(r.status == "PASS" and r.observed_facts and r.recommendation for r in run1)

    invalid_runs = generate_maintenance_report(invalid_fixture.read_text(encoding="utf-8"), section_name="Anime")
    assert any(r.status == "FAIL" for r in invalid_runs), "Expected invalid fixture to report FAIL"

    print("PASS: Offline self-tests succeeded (exact source lines, observed facts vs recommendations separated, deterministic output).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="R02-T060 Anime maintenance pass report")
    parser.add_argument("readme", nargs="?", type=Path, default=Path("README.md"), help="Path to README.md")
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture self-tests")
    parser.add_argument("--all-in-section", action="store_true", help="Check all rows in Anime")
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
    results = generate_maintenance_report(args.readme.read_text(encoding="utf-8"), target_names=targets)

    print(json.dumps([asdict(r) for r in results], indent=2))
    if len(results) != len(SELECTED_ENTRIES) and not args.all_in_section:
        return 1
    return 1 if any(r.status == "FAIL" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
