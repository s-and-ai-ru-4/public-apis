#!/usr/bin/env python3
"""R02-T033: Probable duplicate URL detector for ### Environment in README.md.

Groups exact duplicate URLs and conservative URL-normalization matches
(lowercase scheme/host, default port removal, trailing-slash normalization)
while keeping query parameters and meaningful fragments distinct. Any proposed
deletion requires an explicit manually reviewed pair.
"""

from __future__ import annotations

import argparse
import json
import sys
import unittest
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogue import (  # noqa: E402
    Entry,
    parse_section,
    read_readme_text,
    select_entries,
)

TASK_ID = "R02-T033"
SECTION_NAME = "Environment"
SELECTED_ENTRIES = ["AirNow", "BreezoMeter Pollen", "Calendrier Tempo"]
FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r02-t033"


def normalize_url_conservative(url: str) -> str:
    """Apply conservative URL normalization while preserving query and fragment.

    - Lowercases scheme and hostname.
    - Strips default port (:80 for http, :443 for https).
    - Normalizes empty path or trailing slash on path to canonical form without
      trailing slash (root path normalized to '/').
    - Preserves query parameters and non-empty fragments verbatim so distinct
      query-dependent endpoints and anchors are never merged.
    """
    parts = urllib.parse.urlsplit(url.strip())
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower()
    port = parts.port
    if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        port = None
    netloc = f"{host}:{port}" if port is not None else host
    path = parts.path.rstrip("/") or "/"
    return urllib.parse.urlunsplit((scheme, netloc, path, parts.query, parts.fragment))


def _host_key(url: str) -> str:
    return (urllib.parse.urlsplit(url.strip()).hostname or "").lower()


def detect_duplicates(
    entries: List[Entry],
    manual_reviews: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Group exact duplicates, conservative normalized matches, and same-host pairs."""
    exact_buckets: Dict[str, List[Entry]] = {}
    norm_buckets: Dict[str, List[Entry]] = {}
    host_buckets: Dict[str, List[Entry]] = {}

    for entry in entries:
        exact_buckets.setdefault(entry.url, []).append(entry)
        norm_key = normalize_url_conservative(entry.url)
        norm_buckets.setdefault(norm_key, []).append(entry)
        host_buckets.setdefault(_host_key(entry.url), []).append(entry)

    exact_groups = [
        {
            "url": url,
            "entries": [{"line": e.line, "name": e.name, "url": e.url} for e in grp],
        }
        for url, grp in exact_buckets.items()
        if len(grp) > 1
    ]

    normalized_groups = []
    for norm_url, grp in norm_buckets.items():
        if len(grp) <= 1:
            continue
        distinct_raw = {e.url for e in grp}
        normalized_groups.append(
            {
                "normalized_url": norm_url,
                "kind": "EXACT_AND_NORMALIZED" if len(distinct_raw) > 1 else "EXACT_ONLY",
                "entries": [{"line": e.line, "name": e.name, "url": e.url} for e in grp],
            }
        )

    same_host_review = []
    for host, grp in host_buckets.items():
        if len(grp) <= 1 or not host:
            continue
        # Only report pairs that were NOT already grouped by conservative normalization
        norms = {normalize_url_conservative(e.url) for e in grp}
        if len(norms) > 1:
            same_host_review.append(
                {
                    "host": host,
                    "action": "KEEP_DISTINCT_MANUAL_REVIEW",
                    "reason": "Different path, query parameter, or meaningful fragment.",
                    "entries": [
                        {"line": e.line, "name": e.name, "url": e.url} for e in grp
                    ],
                }
            )

    reviewed_index: Dict[Tuple[int, int], Dict[str, Any]] = {}
    if manual_reviews:
        for rev in manual_reviews.get("reviewed_pairs", []):
            lines = tuple(sorted(int(x) for x in rev.get("lines", [])))
            if len(lines) == 2:
                reviewed_index[(lines[0], lines[1])] = rev

    proposed_deletions = []
    for grp in normalized_groups:
        items = grp["entries"]
        first = items[0]
        for dup in items[1:]:
            key = (min(first["line"], dup["line"]), max(first["line"], dup["line"]))
            review = reviewed_index.get(key)
            if review:
                proposed_deletions.append(
                    {
                        "keep": first,
                        "remove_candidate": dup,
                        "status": "MANUALLY_REVIEWED",
                        "decision": review["decision"],
                        "reviewer": review["reviewer"],
                        "rationale": review["rationale"],
                    }
                )

    return {
        "exact_duplicate_groups": exact_groups,
        "normalized_duplicate_groups": normalized_groups,
        "distinct_same_host_pairs": same_host_review,
        "proposed_deletions": proposed_deletions,
    }


def inspect_readme(
    readme: Optional[Path] = None,
    rev: Optional[str] = None,
) -> Dict[str, Any]:
    """Run duplicate detection scoped to ### Environment and summarize selected entries."""
    text = read_readme_text(readme=readme, rev=rev)
    section = parse_section(text, SECTION_NAME)
    selected = select_entries(section, SELECTED_ENTRIES)
    analysis = detect_duplicates(section.entries)

    selected_summary = []
    for entry in selected:
        norm = normalize_url_conservative(entry.url)
        matches = [
            {"line": other.line, "name": other.name, "url": other.url}
            for other in section.entries
            if other.line != entry.line
            and normalize_url_conservative(other.url) == norm
        ]
        selected_summary.append(
            {
                "line": entry.line,
                "name": entry.name,
                "url": entry.url,
                "normalized_url": norm,
                "duplicate_matches_in_section": matches,
                "status": "DUPLICATE_FOUND" if matches else "UNIQUE",
            }
        )

    return {
        "task": TASK_ID,
        "section": SECTION_NAME,
        "section_line": section.line,
        "source_rev": rev or "working-tree",
        "total_section_entries": len(section.entries),
        "selected_entries": selected_summary,
        "section_analysis": analysis,
    }


class SelfTestSuite(unittest.TestCase):
    def test_exact_and_conservative_normalization_fixture(self) -> None:
        text = (FIXTURE_DIR / "environment_cases.md").read_text(encoding="utf-8")
        manual = json.loads((FIXTURE_DIR / "manual_reviews.json").read_text(encoding="utf-8"))
        section = parse_section(text, SECTION_NAME)
        res = detect_duplicates(section.entries, manual_reviews=manual)

        # Exact duplicate group for https://docs.airnowapi.org/ (lines 4 and 6)
        self.assertEqual(len(res["exact_duplicate_groups"]), 1)
        exact_lines = [e["line"] for e in res["exact_duplicate_groups"][0]["entries"]]
        self.assertEqual(exact_lines, [4, 6])

        # Normalized group includes lines 4, 5, and 6
        self.assertEqual(len(res["normalized_duplicate_groups"]), 1)
        norm_lines = [e["line"] for e in res["normalized_duplicate_groups"][0]["entries"]]
        self.assertEqual(norm_lines, [4, 5, 6])

        # Query parameters and meaningful fragments must remain distinct (not merged)
        distinct_hosts = {p["host"]: p for p in res["distinct_same_host_pairs"]}
        self.assertIn("api.example.org", distinct_hosts)
        self.assertIn("docs.example.org", distinct_hosts)
        for item in res["normalized_duplicate_groups"]:
            for entry in item["entries"]:
                self.assertNotIn("example.org", entry["url"])

        # Only the manually reviewed pair produces a proposed deletion
        self.assertEqual(len(res["proposed_deletions"]), 1)
        self.assertEqual(res["proposed_deletions"][0]["remove_candidate"]["line"], 6)

    def test_unreviewed_duplicate_never_auto_proposed_for_deletion(self) -> None:
        text = (FIXTURE_DIR / "environment_cases.md").read_text(encoding="utf-8")
        section = parse_section(text, SECTION_NAME)
        res = detect_duplicates(section.entries, manual_reviews=None)
        self.assertEqual(res["proposed_deletions"], [])

    def test_query_and_fragment_normalization_preserved(self) -> None:
        self.assertNotEqual(
            normalize_url_conservative("https://api.example.org/v1?mode=a"),
            normalize_url_conservative("https://api.example.org/v1?mode=b"),
        )
        self.assertNotEqual(
            normalize_url_conservative("https://docs.example.org/#section-a"),
            normalize_url_conservative("https://docs.example.org/#section-b"),
        )
        self.assertEqual(
            normalize_url_conservative("HTTPS://Docs.AirNowAPI.org:443"),
            normalize_url_conservative("https://docs.airnowapi.org/"),
        )

    def test_real_readme_environment_has_selected_entries(self) -> None:
        readme_path = Path(__file__).resolve().parents[2] / "README.md"
        if not readme_path.exists():
            self.skipTest("Repository README.md not present")
        report = inspect_readme(readme=readme_path)
        self.assertEqual(
            [e["name"] for e in report["selected_entries"]],
            SELECTED_ENTRIES,
        )
        for item in report["selected_entries"]:
            self.assertEqual(item["status"], "UNIQUE")


def run_self_test() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SelfTestSuite)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="R02-T033 Duplicate detection checker")
    parser.add_argument("--self-test", action="store_true", help="Run offline unit tests")
    parser.add_argument("--readme", type=Path, default=None, help="Path to README.md")
    parser.add_argument("--rev", type=str, default=None, help="Git revision to read README.md from")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    report = inspect_readme(readme=args.readme, rev=args.rev)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"{TASK_ID} — ### {report['section']} (line {report['section_line']}, "
            f"{report['total_section_entries']} entries)"
        )
        for item in report["selected_entries"]:
            print(
                f"  L{item['line']} {item['name']}: {item['status']} | "
                f"{item['url']} (norm={item['normalized_url']})"
            )
        analysis = report["section_analysis"]
        print(
            f"  Exact groups: {len(analysis['exact_duplicate_groups'])}, "
            f"Normalized groups: {len(analysis['normalized_duplicate_groups'])}, "
            f"Distinct same-host pairs: {len(analysis['distinct_same_host_pairs'])}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
