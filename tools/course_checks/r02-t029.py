#!/usr/bin/env python3
"""R02-T029: Access requirements auditor for ### Documents & Productivity.

Verifies authentication, registration, payment, and environment requirements
with mandatory official-resource citations, rejects any saved credentials, and
labels unreachable resources as UNVERIFIED rather than free or broken.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogue import (  # noqa: E402
    make_ssl_context,
    parse_section,
    read_readme_text,
    select_entries,
)

TASK_ID = "R02-T029"
SECTION_NAME = "Documents & Productivity"
SELECTED_ENTRIES = ["AgentPay Doc Tools", "Airtable", "Api2Convert"]
FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r02-t029"

SECRET_PATTERNS = (
    re.compile(r"\bpat[A-Za-z0-9]{10,}\.[A-Za-z0-9]{10,}\b"),
    re.compile(r"\bsk_(?:live|test)_[A-Za-z0-9]{12,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"x-api2convert-api-key:\s*(?!<your-api-key>)[A-Za-z0-9_-]{12,}", re.I),
    re.compile(r"Authorization:\s*Bearer\s+(?!<)[A-Za-z0-9._-]{16,}", re.I),
)


def audit_access_record(record: Dict[str, Any]) -> List[str]:
    """Validate one access-requirements record; return a list of policy violations."""
    errors: List[str] = []
    name = record.get("name", "<unknown>")
    urls = record.get("evidence_urls") or []
    if not urls or not all(
        isinstance(u, str) and u.startswith(("http://", "https://")) for u in urls
    ):
        errors.append(f"{name}: access claim must cite at least one official http(s) URL")

    serialized = json.dumps(record, ensure_ascii=False)
    for pat in SECRET_PATTERNS:
        if pat.search(serialized):
            errors.append(f"{name}: credential or secret token detected in evidence")

    status = record.get("status", "")
    summary = str(record.get("observed_summary", "")).lower()
    if any(w in summary for w in ("timeout", "timed out", "unreachable", "503", "403")):
        if status != "UNVERIFIED":
            errors.append(
                f"{name}: unavailable resource must be labelled UNVERIFIED (got {status!r})"
            )
        if record.get("readme_recommendation") == "REMOVE":
            errors.append(
                f"{name}: must not recommend removal solely from a single automated failure"
            )
    return errors


def classify_probe_outcome(status: Optional[int], body_snippet: str, error: Optional[str]) -> str:
    """Classify a single HTTP probe conservatively without marking failures as free/broken."""
    if error is not None or status is None or status >= 400:
        return "UNVERIFIED"
    if "browser version is not supported" in body_snippet.lower():
        return "UNVERIFIED_JS_GATE"
    if 200 <= status < 300:
        return "VERIFIED"
    return "UNVERIFIED"


def live_probe_entry(url: str, timeout: float = 10.0) -> Dict[str, Any]:
    """Perform a single sequential bounded GET for one selected documentation URL."""
    ctx = make_ssl_context()
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "SAndAI-CourseCheck-R02-T029/1.0"},
    )
    try:
        resp = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        body = resp.read(16384).decode("utf-8", errors="replace")
        snippet = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()[:300]
        return {
            "status": resp.status,
            "final_url": resp.geturl(),
            "acao": resp.headers.get("Access-Control-Allow-Origin"),
            "classification": classify_probe_outcome(resp.status, snippet, None),
            "snippet": snippet,
        }
    except urllib.error.HTTPError as exc:
        return {
            "status": exc.code,
            "final_url": exc.geturl(),
            "classification": "UNVERIFIED",
            "error": f"HTTP {exc.code}",
        }
    except Exception as exc:
        return {
            "status": None,
            "final_url": url,
            "classification": "UNVERIFIED",
            "error": f"{type(exc).__name__}: {exc}",
        }


def inspect_readme(
    readme: Optional[Path] = None,
    rev: Optional[str] = None,
    live: bool = False,
    timeout: float = 10.0,
) -> Dict[str, Any]:
    """Audit ### Documents & Productivity selected entries and cross-check official evidence."""
    text = read_readme_text(readme=readme, rev=rev)
    section = parse_section(text, SECTION_NAME)
    selected = select_entries(section, SELECTED_ENTRIES)
    fixture = json.loads((FIXTURE_DIR / "access_cases.json").read_text(encoding="utf-8"))
    by_name = {item["name"]: item for item in fixture["entries"]}

    results = []
    audit_errors: List[str] = []
    for entry in selected:
        evidence = dict(by_name[entry.name])
        evidence["readme_line"] = entry.line
        evidence["readme_url"] = entry.url
        evidence["readme_auth"] = entry.auth
        evidence["readme_https"] = entry.https
        evidence["readme_cors"] = entry.cors
        if live:
            evidence["live_probe"] = live_probe_entry(entry.url, timeout=timeout)
        audit_errors.extend(audit_access_record(evidence))
        results.append(evidence)

    return {
        "task": TASK_ID,
        "section": SECTION_NAME,
        "section_line": section.line,
        "source_rev": rev or "working-tree",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "audit_errors": audit_errors,
        "selected_entries": results,
    }


class SelfTestSuite(unittest.TestCase):
    def test_offline_access_cases_pass_policy(self) -> None:
        text = (FIXTURE_DIR / "docs_productivity.md").read_text(encoding="utf-8")
        section = parse_section(text, SECTION_NAME)
        self.assertEqual([e.line for e in section.entries], [4, 5, 6, 7])

        payload = json.loads((FIXTURE_DIR / "access_cases.json").read_text(encoding="utf-8"))
        for record in payload["entries"]:
            with self.subTest(entry=record["name"]):
                self.assertEqual(audit_access_record(record), [])

    def test_missing_citation_rejected(self) -> None:
        bad = {
            "name": "NoCitation",
            "status": "VERIFIED",
            "evidence_urls": [],
            "observed_summary": "Requires key.",
        }
        errs = audit_access_record(bad)
        self.assertTrue(any("cite" in e for e in errs))

    def test_credential_leak_rejected(self) -> None:
        bad = {
            "name": "LeakedSecret",
            "status": "VERIFIED",
            "evidence_urls": ["https://example.org/docs"],
            "observed_summary": "Authorization: Bearer abcdefghijklmnopqrstuvwxyz123456",
        }
        errs = audit_access_record(bad)
        self.assertTrue(any("credential" in e for e in errs))

    def test_unavailable_resource_must_be_unverified_not_free_or_broken(self) -> None:
        bad = {
            "name": "TimeoutAPI",
            "status": "FREE",
            "evidence_urls": ["https://timeout.example.org/"],
            "observed_summary": "Request timed out after 10s",
            "readme_recommendation": "REMOVE",
        }
        errs = audit_access_record(bad)
        self.assertEqual(len(errs), 2)
        self.assertEqual(classify_probe_outcome(None, "", "TimeoutError"), "UNVERIFIED")
        self.assertEqual(
            classify_probe_outcome(200, "Your browser version is not supported.", None),
            "UNVERIFIED_JS_GATE",
        )

    def test_real_readme_selected_entries(self) -> None:
        readme_path = Path(__file__).resolve().parents[2] / "README.md"
        if not readme_path.exists():
            self.skipTest("Repository README.md not present")
        report = inspect_readme(readme=readme_path, live=False)
        self.assertEqual(report["audit_errors"], [])
        self.assertEqual([e["name"] for e in report["selected_entries"]], SELECTED_ENTRIES)


def run_self_test() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SelfTestSuite)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="R02-T029 Access requirements auditor")
    parser.add_argument("--self-test", action="store_true", help="Run offline unit tests")
    parser.add_argument("--readme", type=Path, default=None, help="Path to README.md")
    parser.add_argument("--rev", type=str, default=None, help="Git revision to read README.md from")
    parser.add_argument("--live", action="store_true", help="Probe only the 3 selected entries live")
    parser.add_argument("--timeout", type=float, default=10.0, help="Per-request timeout")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    report = inspect_readme(readme=args.readme, rev=args.rev, live=args.live, timeout=args.timeout)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"{TASK_ID} — ### {report['section']} (line {report['section_line']})")
        for item in report["selected_entries"]:
            print(
                f"  L{item['readme_line']} {item['name']}: {item['status']} | "
                f"README Auth={item['readme_auth']} | observed={item['auth_observed']} | "
                f"cites={','.join(item['evidence_urls'])}"
            )
    return 0 if not report["audit_errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
