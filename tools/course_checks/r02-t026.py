#!/usr/bin/env python3
"""R02-T026 - Make checks work offline: Development [README.md].

A fixture-based test suite for parsing and validating ``Development`` category
rows. Runs completely offline: ``--self-test`` replaces the socket layer with
a guard that raises ``NetworkDisabled`` on any connection or DNS lookup.

Every fixture row in ``fixtures/r02-t026/development.md`` has an explicit
expected outcome in ``fixtures/r02-t026/expected.json`` (valid rows,
malformed rows, and rows with unusual URL characters).

Usage::

    python3 tools/course_checks/r02-t026.py --self-test
    python3 tools/course_checks/r02-t026.py [--readme PATH | --rev COMMIT] [--json]
    python3 tools/course_checks/r02-t026.py --live
"""

from __future__ import annotations

import argparse
import contextlib
import json
import socket
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, Iterator, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue as cat  # noqa: E402

TASK = "r02-t026"
CATEGORY = "Development"
SELECTED = ["Userstack", "24 Pull Requests", "Aether Bridge"]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / TASK


def validate_row(entry: cat.Entry) -> Dict[str, object]:
    """Validate one parsed Entry against CONTRIBUTING.md rules."""
    errors = (
        list(entry.errors)
        + cat.padding_problems(entry)
        + cat.url_problems(entry)
        + cat.validate_values(entry)
    )
    return {
        "line": entry.line,
        "name": entry.name,
        "url": entry.url,
        "outcome": "VALID" if not errors else "INVALID",
        "errors": errors,
    }


def validate_section(text: str, category: str = CATEGORY) -> List[Dict[str, object]]:
    """Parse and validate all rows inside ``category`` preserving line numbers."""
    return [validate_row(e) for e in cat.find_section(text, category).entries]


class NetworkDisabled(RuntimeError):
    """Raised when an offline test attempts any network or DNS operation."""


@contextlib.contextmanager
def network_disabled() -> Iterator[None]:
    """Block sockets and DNS lookups for the duration of the block."""
    def refuse(*_a, **_k):
        raise NetworkDisabled("network access attempted during offline test")

    saved = (
        socket.socket.connect,
        socket.socket.connect_ex,
        socket.create_connection,
        socket.getaddrinfo,
        socket.gethostbyname,
    )
    socket.socket.connect = refuse          # type: ignore[assignment]
    socket.socket.connect_ex = refuse       # type: ignore[assignment]
    socket.create_connection = refuse       # type: ignore[assignment]
    socket.getaddrinfo = refuse             # type: ignore[assignment]
    socket.gethostbyname = refuse           # type: ignore[assignment]
    try:
        yield
    finally:
        (
            socket.socket.connect,
            socket.socket.connect_ex,
            socket.create_connection,
            socket.getaddrinfo,
            socket.gethostbyname,
        ) = saved


class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = (FIXTURES / "development.md").read_text(encoding="utf-8")
        cls.expected = json.loads((FIXTURES / "expected.json").read_text(encoding="utf-8"))
        cls.results = {r["line"]: r for r in validate_section(cls.text)}

    def test_every_fixture_row_has_an_expectation(self) -> None:
        self.assertEqual(sorted(self.results), sorted(int(k) for k in self.expected))

    def test_expected_outcomes(self) -> None:
        for line, exp in self.expected.items():
            with self.subTest(line=line, case=exp["case"]):
                got = self.results[int(line)]
                self.assertEqual(got["outcome"], exp["outcome"], got["errors"])
                if "error" in exp:
                    self.assertTrue(
                        any(exp["error"] in e for e in got["errors"]),
                        f"expected error containing {exp['error']!r}, got {got['errors']}",
                    )
                if "url" in exp:
                    self.assertEqual(got["url"], exp["url"])
                if "name" in exp:
                    self.assertEqual(got["name"], exp["name"])

    def test_selected_entries_are_valid(self) -> None:
        names = {r["name"]: r for r in self.results.values()}
        for name in SELECTED:
            with self.subTest(name=name):
                self.assertEqual(names[name]["outcome"], "VALID", names[name]["errors"])

    def test_network_guard_is_active(self) -> None:
        with self.assertRaises(NetworkDisabled):
            urllib.request.urlopen("https://example.org/", timeout=1)

    def test_real_readme_section_parses_offline(self) -> None:
        rows = validate_section(cat.read_text())
        self.assertGreaterEqual(len(rows), 3)
        by_name = {r["name"]: r for r in rows}
        for name in SELECTED:
            with self.subTest(name=name):
                self.assertIn(name, by_name)
                self.assertEqual(by_name[name]["outcome"], "VALID", by_name[name]["errors"])


def self_test() -> int:
    with network_disabled():
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(FixtureTests)
        result = unittest.TextTestRunner(verbosity=2, stream=sys.stdout).run(suite)
    return 0 if result.wasSuccessful() else 1


def live_probe(text: str, timeout: float = 10.0) -> List[Dict[str, object]]:
    """Optional low-concurrency probe of the fixed selected entry list."""
    out = []
    section = cat.find_section(text, CATEGORY)
    for e in section.entries:
        if e.name not in SELECTED:
            continue
        status, detail = None, ""
        for method in ("HEAD", "GET"):
            try:
                req = urllib.request.Request(
                    e.url,
                    method=method,
                    headers={"User-Agent": "course-check/1.0"},
                )
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    status = resp.status
                break
            except urllib.error.HTTPError as exc:
                status = exc.code
                if exc.code not in (405, 501):
                    break
            except Exception as exc:  # noqa: BLE001 - report, never remove
                detail = f"{type(exc).__name__}: {exc}"
                break
        out.append({
            "name": e.name,
            "url": e.url,
            "status": status,
            "detail": detail,
            "action": "none (informational; one failed request never removes a link)",
        })
    return out


def render(rows: List[Dict[str, object]]) -> str:
    valid_count = sum(1 for r in rows if r["outcome"] == "VALID")
    invalid_rows = [r for r in rows if r["outcome"] != "VALID"]
    selected_rows = [r for r in rows if r["name"] in SELECTED]
    out = [
        f"# {TASK}: offline validation - {CATEGORY}",
        "",
        f"Total entries: {len(rows)} ({valid_count} VALID, {len(invalid_rows)} INVALID).",
        "",
        "## Selected entries",
        "",
        cat.markdown_table(
            ["Line", "API", "Outcome", "Errors"],
            [
                [r["line"], r["name"] or "-", r["outcome"], "; ".join(r["errors"]) or "-"]
                for r in selected_rows
            ],
        ),
        "",
        "## Invalid rows in section",
        "",
    ]
    if invalid_rows:
        out.append(
            cat.markdown_table(
                ["Line", "API", "Outcome", "Errors"],
                [
                    [r["line"], r["name"] or "-", r["outcome"], "; ".join(r["errors"]) or "-"]
                    for r in invalid_rows
                ],
            )
        )
    else:
        out.append("None.")
    return "\n".join(out) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--live", action="store_true", help="optional network probe of the selected entries")
    p.add_argument("--readme")
    p.add_argument("--rev")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    text = cat.read_text(a.readme, a.rev)
    if a.live:
        print(json.dumps(live_probe(text), indent=2))
        return 0
    rows = validate_section(text)
    print(json.dumps(rows, indent=2, ensure_ascii=False) if a.json else render(rows), end="")
    by_name = {r["name"]: r for r in rows}
    return 0 if all(by_name.get(name, {}).get("outcome") == "VALID" for name in SELECTED) else 1


if __name__ == "__main__":
    sys.exit(main())
