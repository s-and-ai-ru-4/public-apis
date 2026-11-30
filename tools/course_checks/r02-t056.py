#!/usr/bin/env python3
"""Offline-first parser and validator for Finance entries (R02-T056)."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

SELECTED_ENTRIES = (
    "Marketstack",
    "Aletheia",
    "Alpaca",
)

ROW_RE = re.compile(
    r"^\|\s*\[(?P<name>[^\]]+)\]\((?P<url>[^)\s]+)\)\s*\|"
    r"\s*(?P<desc>[^|]*)\|"
    r"\s*(?P<auth>[^|]*)\|"
    r"\s*(?P<https>[^|]*)\|"
    r"\s*(?P<cors>[^|]*)\|\s*$"
)

VALID_HTTPS = {"Yes", "No"}
VALID_CORS = {"Yes", "No", "Unknown"}


@dataclass
class ParsedEntry:
    line_number: int
    name: str
    url: str
    description: str
    auth: str
    https: str
    cors: str
    errors: list[str]

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


def extract_finance_lines(lines: list[str]) -> list[tuple[int, str]]:
    """Return (1-based line_number, line_text) pairs inside the Finance section."""
    in_finance = False
    section_level = 0
    collected: list[tuple[int, str]] = []

    for idx, raw in enumerate(lines, start=1):
        line = raw.rstrip("\r\n")
        heading_match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if heading_match:
            level = len(heading_match.group(1))
            title = heading_match.group(2).strip().lower()
            if not in_finance:
                if title == "finance":
                    in_finance = True
                    section_level = level
                continue
            if level <= section_level and title != "finance":
                break

        if in_finance:
            collected.append((idx, line))

    return collected


def validate_url(raw_url: str) -> list[str]:
    errors: list[str] = []
    if any(ch.isspace() for ch in raw_url):
        errors.append("url contains whitespace")
    parsed = urllib.parse.urlsplit(raw_url)
    if parsed.scheme not in {"http", "https"}:
        errors.append("url must use http or https scheme")
    if not parsed.netloc:
        errors.append("url missing hostname")
    return errors


def parse_finance_rows(section_lines: Iterable[tuple[int, str]]) -> list[ParsedEntry]:
    results: list[ParsedEntry] = []
    for line_no, line in section_lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        if re.match(r"^\|[\s:\-|]+\|$", stripped):
            continue
        if re.match(r"^\|\s*API\s*\|\s*Description\s*\|\s*Auth\s*\|\s*HTTPS\s*\|\s*CORS\s*\|$", stripped, re.IGNORECASE):
            continue

        match = ROW_RE.match(stripped)
        if not match:
            results.append(
                ParsedEntry(
                    line_number=line_no,
                    name="",
                    url="",
                    description="",
                    auth="",
                    https="",
                    cors="",
                    errors=["malformed markdown table row"],
                )
            )
            continue

        name = match.group("name").strip()
        url = match.group("url").strip()
        desc = match.group("desc").strip()
        auth = match.group("auth").strip()
        https = match.group("https").strip()
        cors = match.group("cors").strip()

        errors: list[str] = []
        if not name:
            errors.append("missing entry name")
        if not desc:
            errors.append("missing description")
        if not auth:
            errors.append("missing auth value")
        if https not in VALID_HTTPS:
            errors.append(f"unexpected HTTPS value: {https!r}")
        if cors not in VALID_CORS:
            errors.append(f"unexpected CORS value: {cors!r}")
        errors.extend(validate_url(url))

        results.append(
            ParsedEntry(
                line_number=line_no,
                name=name,
                url=url,
                description=desc,
                auth=auth,
                https=https,
                cors=cors,
                errors=errors,
            )
        )
    return results


def check_live_urls(entries: list[ParsedEntry], timeout: float = 5.0, max_workers: int = 2) -> list[dict]:
    """Optional live check; never mutates or drops catalogue entries on network failure."""
    selected = [
        e for e in entries
        if any(sel.lower() in e.name.lower() for sel in SELECTED_ENTRIES) and e.ok
    ]

    def _probe(entry: ParsedEntry) -> dict:
        req = urllib.request.Request(entry.url, method="HEAD", headers={"User-Agent": "r02-t056-check/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return {"line_number": entry.line_number, "name": entry.name, "url": entry.url, "status": resp.status, "reachable": True}
        except urllib.error.HTTPError as exc:
            return {"line_number": entry.line_number, "name": entry.name, "url": entry.url, "status": exc.code, "reachable": exc.code < 500}
        except Exception as exc:
            return {"line_number": entry.line_number, "name": entry.name, "url": entry.url, "status": None, "reachable": False, "error": str(exc)}

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(_probe, selected))


def run_self_test(expect_failure_injection: bool = False) -> int:
    sample = "\n".join([
        "### Finance",
        "",
        "| API | Description | Auth | HTTPS | CORS |",
        "| :--- | :--- | :--- | :--- | :--- |",
        "| [Marketstack](https://marketstack.com/?utm_source=Github&utm_medium=Referral&utm_campaign=Public-apis-repo-Best-sellers) | Stock market data | apiKey | Yes | Unknown |",
        "| [Aletheia](https://aletheiaapi.com/) | Financial data API | apiKey | Yes | Unknown |",
        "| [Alpaca](https://docs.alpaca.markets/us/docs/about-market-data-api) | Market data API | apiKey | Yes | No |",
        "| [BrokenRow](https://example.com/a) | Missing CORS column | apiKey | Yes |",
    ]).splitlines(keepends=True)

    section = extract_finance_lines(sample)
    parsed = parse_finance_rows(section)

    assert len(parsed) == 4, f"expected 4 rows, got {len(parsed)}"
    assert [p.line_number for p in parsed] == [5, 6, 7, 8], "line numbers must match source lines"
    assert parsed[0].ok, f"Marketstack with query params should be valid: {parsed[0].errors}"
    assert parsed[1].ok and parsed[2].ok, "Aletheia and Alpaca should be valid"
    assert not parsed[3].ok, "Malformed row must be flagged"

    if expect_failure_injection:
        assert False, "simulated assertion failure for non-zero exit verification"

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Finance entries in README.md offline.")
    parser.add_argument("--input", type=Path, default=Path("README.md"), help="Path to README.md or fixture")
    parser.add_argument("--self-test", action="store_true", help="Run built-in offline fixture self-tests")
    parser.add_argument("--simulate-fail", action="store_true", help="Force an assertion failure in --self-test")
    parser.add_argument("--live", action="store_true", help="Run optional live probes on selected entries")
    parser.add_argument("--timeout", type=float, default=5.0, help="Per-request timeout in seconds for --live")
    args = parser.parse_args()

    try:
        if args.self_test:
            code = run_self_test(expect_failure_injection=args.simulate_fail)
            print("SELF-TEST PASSED")
            return code

        raw_lines = args.input.read_text(encoding="utf-8").splitlines(keepends=True)
        section = extract_finance_lines(raw_lines)
        entries = parse_finance_rows(section)
        payload: dict[str, object] = {
            "source": str(args.input),
            "selected_entries": list(SELECTED_ENTRIES),
            "total_parsed": len(entries),
            "invalid_count": sum(1 for e in entries if not e.ok),
            "entries": [asdict(e) for e in entries],
        }
        if args.live:
            payload["live_probes"] = check_live_urls(entries, timeout=args.timeout)

        print(json.dumps(payload, indent=2))
        return 0 if all(e.ok for e in entries) else 1
    except AssertionError as exc:
        print(f"ASSERTION FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
