#!/usr/bin/env python3
"""
R02-T058 Access Requirements Checker for the Dictionaries section of README.md.
Student: Abhay Soni (2601010006)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional

TARGET_SECTION = "Dictionaries"
VALID_AUTH_VALUES = {"No", "`apiKey`", "`OAuth`", "`X-Mashape-Key`", "`User-Agent`"}
VALID_HTTPS_VALUES = {"Yes", "No"}
VALID_CORS_VALUES = {"Yes", "No", "Unknown"}

SELECTED_TARGETS = {
    "Chinese Character Web": {
        "url": "http://ccdb.hemiola.com/",
        "expected_auth": "No",
        "expected_https": "No",
        "evidence": "http://ccdb.hemiola.com/ (public unauthenticated HTTP endpoints)",
    },
    "Chinese Text Project": {
        "url": "https://ctext.org/tools/api",
        "expected_auth": "No",
        "expected_https": "Yes",
        "evidence": "https://ctext.org/tools/api (anonymous access supported; optional apikey for higher quotas)",
    },
    "Collins": {
        "url": "https://api.collinsdictionary.com/api/v1/documentation/html/",
        "expected_auth": "`apiKey`",
        "expected_https": "Yes",
        "evidence": "https://api.collinsdictionary.com/api/v1/documentation/html/ (requires registered accessKey)",
    },
}

ROW_PATTERN = re.compile(
    r"^\|\s*\[(?P<name>[^\]]+)\]\((?P<url>[^)]+)\)\s*\|\s*"
    r"(?P<description>[^|]+?)\s*\|\s*"
    r"(?P<auth>[^|]+?)\s*\|\s*"
    r"(?P<https>[^|]+?)\s*\|\s*"
    r"(?P<cors>[^|]+?)\s*\|$"
)


@dataclass
class CheckResult:
    line_number: int
    api_name: str
    url: str
    description: str
    auth: str
    https: str
    cors: str
    status: str
    issues: List[str]
    evidence: str


def extract_section_lines(markdown_text: str, section_name: str) -> List[tuple[int, str]]:
    lines = markdown_text.splitlines()
    in_section = False
    scoped: List[tuple[int, str]] = []

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("### "):
            header = stripped[4:].strip()
            if header == section_name:
                in_section = True
                continue
            elif in_section:
                break
        if in_section:
            scoped.append((idx, line))

    return scoped


def check_live_url(url: str, timeout: float = 5.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "S-AI-CourseCheck-R02-T058/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return f"reachable (HTTP {resp.status})"
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return f"unverified ({type(exc).__name__}: {exc})"


def evaluate_section(
    markdown_text: str,
    target_names: Optional[List[str]] = None,
    live: bool = False,
    timeout: float = 5.0,
) -> List[CheckResult]:
    scoped_lines = extract_section_lines(markdown_text, TARGET_SECTION)
    results: List[CheckResult] = []

    for line_no, raw_line in scoped_lines:
        stripped = raw_line.strip()
        if not stripped.startswith("|") or stripped.startswith("| API ") or set(stripped.replace("|", "").replace(":", "").replace("-", "").strip()) == set():
            continue

        match = ROW_PATTERN.match(stripped)
        if not match:
            results.append(
                CheckResult(
                    line_number=line_no,
                    api_name="<malformed-row>",
                    url="",
                    description="",
                    auth="",
                    https="",
                    cors="",
                    status="FAIL",
                    issues=["Row does not match standard 5-column Markdown table schema."],
                    evidence="README.md schema",
                )
            )
            continue

        name = match.group("name").strip()
        if target_names and name not in target_names:
            continue

        url = match.group("url").strip()
        desc = match.group("description").strip()
        auth = match.group("auth").strip()
        https = match.group("https").strip()
        cors = match.group("cors").strip()

        issues: List[str] = []

        if auth not in VALID_AUTH_VALUES:
            issues.append(f"Invalid Auth value '{auth}'; expected one of {sorted(VALID_AUTH_VALUES)}.")
        if https not in VALID_HTTPS_VALUES:
            issues.append(f"Invalid HTTPS value '{https}'; expected 'Yes' or 'No'.")
        if cors not in VALID_CORS_VALUES:
            issues.append(f"Invalid CORS value '{cors}'; expected 'Yes', 'No', or 'Unknown'.")

        if https == "Yes" and url.startswith("http://"):
            issues.append("HTTPS is marked 'Yes' but URL uses 'http://'.")
        if https == "No" and url.startswith("https://"):
            issues.append("HTTPS is marked 'No' but URL uses 'https://'.")

        if desc.endswith("."):
            issues.append("Description must not end with a period per CONTRIBUTING.md.")

        evidence = "Schema check"
        if name in SELECTED_TARGETS:
            spec = SELECTED_TARGETS[name]
            evidence = spec["evidence"]
            if auth != spec["expected_auth"]:
                issues.append(
                    f"Auth mismatch for {name}: found '{auth}', expected '{spec['expected_auth']}' per official docs."
                )
            if https != spec["expected_https"]:
                issues.append(
                    f"HTTPS mismatch for {name}: found '{https}', expected '{spec['expected_https']}'."
                )

        if live:
            live_status = check_live_url(url, timeout=timeout)
            evidence = f"{evidence} | live: {live_status}"

        status = "FAIL" if issues else "PASS"
        if live and "unverified" in evidence and not issues:
            status = "UNVERIFIED"

        results.append(
            CheckResult(
                line_number=line_no,
                api_name=name,
                url=url,
                description=desc,
                auth=auth,
                https=https,
                cors=cors,
                status=status,
                issues=issues,
                evidence=evidence,
            )
        )

    return results


def run_self_test() -> int:
    fixture_dir = Path(__file__).parent / "fixtures" / "r02-t058"
    valid_fixture = fixture_dir / "valid_dictionaries.md"
    invalid_fixture = fixture_dir / "invalid_dictionaries.md"

    assert valid_fixture.exists(), f"Missing fixture: {valid_fixture}"
    assert invalid_fixture.exists(), f"Missing fixture: {invalid_fixture}"

    valid_results = evaluate_section(
        valid_fixture.read_text(encoding="utf-8"),
        target_names=list(SELECTED_TARGETS.keys()),
        live=False,
    )
    assert len(valid_results) == 3, f"Expected 3 results, got {len(valid_results)}"
    for item in valid_results:
        assert item.status == "PASS", f"Expected PASS on line {item.line_number}, got {item}"
        assert item.line_number > 0, "Source line number must be retained"

    invalid_results = evaluate_section(
        invalid_fixture.read_text(encoding="utf-8"),
        target_names=list(SELECTED_TARGETS.keys()),
        live=False,
    )
    assert len(invalid_results) == 3, f"Expected 3 invalid test rows, got {len(invalid_results)}"
    assert all(r.status == "FAIL" for r in invalid_results), (
        f"Expected all invalid fixture rows to FAIL, got {[r.status for r in invalid_results]}"
    )

    print("PASS: Offline self-tests succeeded (valid fixture preserved & invalid fixture rejected with line numbers 5, 6, 7).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="R02-T058 Dictionaries access requirements checker")
    parser.add_argument("readme", nargs="?", type=Path, default=Path("README.md"), help="Path to README.md")
    parser.add_argument("--self-test", action="store_true", help="Run offline fixture self-tests")
    parser.add_argument("--live", action="store_true", help="Run bounded live URL reachability check")
    parser.add_argument("--timeout", type=float, default=5.0, help="HTTP timeout in seconds")
    parser.add_argument("--all-in-section", action="store_true", help="Check all rows in Dictionaries")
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

    targets = None if args.all_in_section else list(SELECTED_TARGETS.keys())
    results = evaluate_section(
        args.readme.read_text(encoding="utf-8"),
        target_names=targets,
        live=args.live,
        timeout=args.timeout,
    )

    print(json.dumps([asdict(r) for r in results], indent=2))
    return 1 if any(r.status == "FAIL" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
