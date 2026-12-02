#!/usr/bin/env python3
"""R02-T030: Repeatable scoped maintenance pass for ### Animals in README.md.

Produces a deterministic, one-command report for the selected entries with
exact source line numbers, before/after metadata, separated observed facts and
recommendations, and manual decisions backed by reproducible offline fixtures.
"""

from __future__ import annotations

import argparse
import json
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogue import (  # noqa: E402
    Entry,
    make_ssl_context,
    parse_section,
    read_readme_text,
)

TASK_ID = "R02-T030"
SECTION_NAME = "Animals"
SELECTED_TARGETS = [
    ("Axolotl", "https://theaxolotlapi.netlify.app/"),
    ("Breed Health Score", "https://breedhealthscore.com/developers/"),
    ("Cat Facts", "https://alexwohlbruck.github.io/cat-facts/"),
]
SELECTED_ENTRIES = [name for name, _ in SELECTED_TARGETS]
FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r02-t030"


def select_target_entries(section) -> List[Entry]:
    """Match selected entries by both name and exact URL to avoid name collisions."""
    selected: List[Entry] = []
    for name, url in SELECTED_TARGETS:
        matches = [e for e in section.entries if e.name == name and e.url == url]
        if not matches:
            raise ValueError(
                f"Selected entry ({name!r}, {url!r}) not found in ### {section.title}"
            )
        selected.extend(matches)
    return selected


def _entry_metadata(entry: Entry) -> Dict[str, str]:
    return {
        "url": entry.url,
        "description": entry.description,
        "auth": entry.auth,
        "https": entry.https,
        "cors": entry.cors,
    }


def _live_probe(url: str, timeout: float = 10.0) -> Dict[str, Any]:
    ctx = make_ssl_context()
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "SAndAI-CourseCheck-R02-T030/1.0"},
    )
    try:
        resp = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        return {
            "url": url,
            "http_status": resp.status,
            "final_url": resp.geturl(),
            "error": None,
            "observed_fact": f"Live HTTP {resp.status} at {resp.geturl()}",
        }
    except urllib.error.HTTPError as exc:
        return {
            "url": url,
            "http_status": exc.code,
            "final_url": exc.geturl(),
            "error": f"HTTP_{exc.code}",
            "observed_fact": f"Live HTTP {exc.code} at {exc.geturl()}",
        }
    except Exception as exc:
        return {
            "url": url,
            "http_status": None,
            "final_url": url,
            "error": f"{type(exc).__name__}: {exc}",
            "observed_fact": f"Automated request failed ({type(exc).__name__}); requires manual check.",
        }


def build_maintenance_report(
    readme: Optional[Path] = None,
    rev: Optional[str] = None,
    probes_path: Optional[Path] = None,
    decisions_path: Optional[Path] = None,
    live: bool = False,
    timeout: float = 10.0,
) -> Dict[str, Any]:
    """Generate a deterministic maintenance report separating facts from recommendations."""
    text = read_readme_text(readme=readme, rev=rev)
    section = parse_section(text, SECTION_NAME)
    entries = select_target_entries(section)

    probe_data = json.loads(
        (probes_path or (FIXTURE_DIR / "probe_fixtures.json")).read_text(encoding="utf-8")
    )
    decision_data = json.loads(
        (decisions_path or (FIXTURE_DIR / "manual_decisions.json")).read_text(encoding="utf-8")
    )

    items = []
    for entry in entries:
        before = _entry_metadata(entry)
        if live:
            probe = _live_probe(entry.url, timeout=timeout)
        else:
            probe = probe_data["probes"].get(entry.name)
            if probe is None:
                raise ValueError(f"Missing probe fixture for {entry.name!r}")

        manual = decision_data["decisions"].get(entry.name)
        if manual is None:
            raise ValueError(f"Missing manual decision for {entry.name!r}")

        # Never recommend REMOVE solely due to a single automated request failure
        decision_code = manual["decision"]
        if probe.get("error") is not None and decision_code == "REMOVE":
            raise ValueError(
                f"{entry.name}: removal prohibited solely on automated probe failure"
            )

        after = dict(before)
        if manual.get("proposed_after"):
            after.update(manual["proposed_after"])

        items.append(
            {
                "name": entry.name,
                "source_line": entry.line,
                "before_metadata": before,
                "after_metadata": after,
                "changed": before != after,
                "observed_facts": {
                    "observation_date": probe_data["observation_date"],
                    "url": probe["url"],
                    "http_status": probe["http_status"],
                    "final_url": probe["final_url"],
                    "error": probe["error"],
                    "summary": probe["observed_fact"],
                },
                "recommendations": {
                    "decision": decision_code,
                    "reviewer": manual["reviewer"],
                    "rationale": manual["rationale"],
                    "catalogue_edit_needed": before != after,
                },
            }
        )

    return {
        "task": TASK_ID,
        "section": SECTION_NAME,
        "section_line": section.line,
        "source_rev": rev or "working-tree",
        "observation_date": probe_data["observation_date"],
        "mode": "live" if live else "offline-fixture",
        "entries": items,
    }


def render_markdown_report(report: Dict[str, Any]) -> str:
    """Render deterministic Markdown separating Observed Facts and Recommendations."""
    lines = [
        f"# Maintenance Pass Report — {report['task']} (### {report['section']}, line {report['section_line']})",
        "",
        f"- Source: `{report['source_rev']}`",
        f"- Mode: `{report['mode']}`",
        f"- Observation date: `{report['observation_date']}`",
        "",
        "## Before / After Metadata",
        "",
        "| Line | API | Before (Auth / HTTPS / CORS) | After (Auth / HTTPS / CORS) | Changed |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in report["entries"]:
        b = item["before_metadata"]
        a = item["after_metadata"]
        lines.append(
            f"| L{item['source_line']} | {item['name']} | "
            f"{b['auth']} / {b['https']} / {b['cors']} | "
            f"{a['auth']} / {a['https']} / {a['cors']} | "
            f"{'Yes' if item['changed'] else 'No'} |"
        )

    lines.extend(["", "## Observed Facts", ""])
    for item in report["entries"]:
        f = item["observed_facts"]
        lines.append(
            f"- **L{item['source_line']} {item['name']}** (`{f['url']}`): "
            f"status=`{f['http_status']}`, error=`{f['error']}` — {f['summary']}"
        )

    lines.extend(["", "## Recommendations & Manual Decisions", ""])
    for item in report["entries"]:
        r = item["recommendations"]
        lines.append(
            f"- **L{item['source_line']} {item['name']}**: `{r['decision']}` "
            f"(reviewer: {r['reviewer']}) — {r['rationale']}"
        )

    return "\n".join(lines) + "\n"


class SelfTestSuite(unittest.TestCase):
    def test_deterministic_stable_output_on_fixtures(self) -> None:
        fixture_readme = FIXTURE_DIR / "animals.md"
        r1 = build_maintenance_report(readme=fixture_readme)
        r2 = build_maintenance_report(readme=fixture_readme)
        self.assertEqual(json.dumps(r1, sort_keys=True), json.dumps(r2, sort_keys=True))
        self.assertEqual(render_markdown_report(r1), render_markdown_report(r2))

    def test_exact_lines_and_fact_recommendation_separation(self) -> None:
        fixture_readme = FIXTURE_DIR / "animals.md"
        report = build_maintenance_report(readme=fixture_readme)
        self.assertEqual([e["source_line"] for e in report["entries"]], [4, 5, 6])
        for item in report["entries"]:
            self.assertIn("observed_facts", item)
            self.assertIn("recommendations", item)
            self.assertIn("before_metadata", item)
            self.assertIn("after_metadata", item)
        md = render_markdown_report(report)
        self.assertIn("## Observed Facts", md)
        self.assertIn("## Recommendations & Manual Decisions", md)

    def test_single_timeout_never_removes_entry(self) -> None:
        fixture_readme = FIXTURE_DIR / "animals.md"
        report = build_maintenance_report(readme=fixture_readme)
        bhs = [e for e in report["entries"] if e["name"] == "Breed Health Score"][0]
        self.assertEqual(bhs["observed_facts"]["error"], "TLS_HANDSHAKE_TIMEOUT")
        self.assertEqual(bhs["recommendations"]["decision"], "HOLD_UNVERIFIED_TIMEOUT")
        self.assertFalse(bhs["changed"])

    def test_missing_decision_raises_failure(self) -> None:
        bad_decisions = FIXTURE_DIR / "_tmp_missing_decision.json"
        bad_decisions.write_text('{"decisions": {}}', encoding="utf-8")
        try:
            with self.assertRaises(ValueError):
                build_maintenance_report(
                    readme=FIXTURE_DIR / "animals.md",
                    decisions_path=bad_decisions,
                )
        finally:
            bad_decisions.unlink(missing_ok=True)

    def test_real_readme_animals_section(self) -> None:
        readme_path = Path(__file__).resolve().parents[2] / "README.md"
        if not readme_path.exists():
            self.skipTest("Repository README.md not present")
        report = build_maintenance_report(readme=readme_path)
        self.assertEqual([e["name"] for e in report["entries"]], SELECTED_ENTRIES)
        self.assertEqual([e["source_line"] for e in report["entries"]], [215, 216, 217])


def run_self_test() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SelfTestSuite)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="R02-T030 Maintenance workflow report")
    parser.add_argument("--self-test", action="store_true", help="Run offline unit tests")
    parser.add_argument("--readme", type=Path, default=None, help="Path to README.md")
    parser.add_argument("--rev", type=str, default=None, help="Git revision to read README.md from")
    parser.add_argument("--live", action="store_true", help="Probe only the 3 selected entries live")
    parser.add_argument("--timeout", type=float, default=10.0, help="Per-request timeout")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    report = build_maintenance_report(
        readme=args.readme,
        rev=args.rev,
        live=args.live,
        timeout=args.timeout,
    )
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render_markdown_report(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
