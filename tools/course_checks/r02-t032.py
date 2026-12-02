#!/usr/bin/env python3
"""R02-T032: Redirect verification checker for ### Food & Drink in README.md.

Resolves HTTP redirect chains within a bounded request budget and classifies
direct 200s, permanent moves, temporary redirects, redirect loops, login
walls, and transient failures without ever removing links on a single failure.
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogue import (  # noqa: E402
    make_ssl_context,
    parse_section,
    read_readme_text,
    select_entries,
)

TASK_ID = "R02-T032"
SECTION_NAME = "Food & Drink"
SELECTED_ENTRIES = ["BaconMockup", "CalorieNinjas", "Chomp"]
DEFAULT_MAX_HOPS = 5
DEFAULT_TIMEOUT = 10.0
FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "r02-t032"

LOGIN_PATH_HINTS = ("/login", "/signin", "/sign-in", "/auth/login", "/sso")
LOGIN_TITLE_HINTS = ("sign in", "log in", "login required", "authentication required")


@dataclass
class Hop:
    url: str
    status: Optional[int] = None
    location: Optional[str] = None
    error: Optional[str] = None
    title: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return {
            "url": self.url,
            "status": self.status,
            "location": self.location,
            "error": self.error,
            "title": self.title,
        }


@dataclass
class RedirectResult:
    name: str
    line: int
    original_url: str
    final_url: str
    classification: str
    recommendation: str
    observation_date: str
    hops: List[Hop] = field(default_factory=list)
    note: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "line": self.line,
            "original_url": self.original_url,
            "final_url": self.final_url,
            "classification": self.classification,
            "recommendation": self.recommendation,
            "observation_date": self.observation_date,
            "hop_count": len(self.hops),
            "hops": [h.as_dict() for h in self.hops],
            "note": self.note,
        }


def _looks_like_login_wall(url: str, status: Optional[int], title: str) -> bool:
    parsed = urllib.parse.urlsplit(url)
    path_lower = parsed.path.lower()
    if any(hint in path_lower for hint in LOGIN_PATH_HINTS):
        return True
    if status == 401:
        return True
    title_lower = title.lower()
    return any(hint in title_lower for hint in LOGIN_TITLE_HINTS)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def live_fetch(url: str, timeout: float = DEFAULT_TIMEOUT) -> Hop:
    """Perform one non-redirecting HTTP GET with bounded timeout."""
    ctx = make_ssl_context()
    opener = urllib.request.build_opener(
        _NoRedirect, urllib.request.HTTPSHandler(context=ctx)
    )
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "SAndAI-CourseCheck-R02-T032/1.0 (+https://github.com/s-and-ai-ru-4/public-apis)"
        },
        method="GET",
    )
    try:
        resp = opener.open(req, timeout=timeout)
        body = resp.read(16384).decode("utf-8", errors="replace")
        title = _extract_title(body)
        return Hop(url=url, status=resp.status, title=title)
    except urllib.error.HTTPError as exc:
        loc = exc.headers.get("Location")
        title = ""
        try:
            body = exc.read(8192).decode("utf-8", errors="replace")
            title = _extract_title(body)
        except Exception:
            pass
        return Hop(url=url, status=exc.code, location=loc, title=title)
    except TimeoutError:
        return Hop(url=url, error="TIMEOUT")
    except urllib.error.URLError as exc:
        reason = str(exc.reason)
        if "timed out" in reason.lower():
            return Hop(url=url, error="TIMEOUT")
        return Hop(url=url, error=f"URL_ERROR: {reason}")
    except Exception as exc:
        return Hop(url=url, error=f"{type(exc).__name__}: {exc}")


def _extract_title(html: str) -> str:
    import re

    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    if not m:
        return ""
    return re.sub(r"\s+", " ", m.group(1)).strip()


def make_fixture_fetcher(responses: Dict[str, Dict[str, Any]]) -> Callable[[str], Hop]:
    """Create an offline deterministic fetcher from a fixture response map."""

    def _fetch(url: str) -> Hop:
        spec = responses.get(url)
        if spec is None:
            return Hop(url=url, error="FIXTURE_MISSING")
        if "error" in spec:
            return Hop(url=url, error=str(spec["error"]))
        return Hop(
            url=url,
            status=spec.get("status"),
            location=spec.get("location"),
            title=str(spec.get("title", "")),
        )

    return _fetch


def verify_redirect_chain(
    name: str,
    line: int,
    url: str,
    fetcher: Callable[[str], Hop],
    max_hops: int = DEFAULT_MAX_HOPS,
    observation_date: Optional[str] = None,
) -> RedirectResult:
    """Resolve redirect chain with bounded hop budget and classify the outcome."""
    obs_date = observation_date or datetime.now(timezone.utc).date().isoformat()
    current = url
    visited = set()
    hops: List[Hop] = []
    redirect_codes: List[int] = []

    for _ in range(max_hops + 1):
        if current in visited:
            return RedirectResult(
                name=name,
                line=line,
                original_url=url,
                final_url=current,
                classification="REDIRECT_LOOP",
                recommendation="HOLD_MANUAL_REVIEW",
                observation_date=obs_date,
                hops=hops,
                note=f"Cycle detected returning to {current}",
            )
        visited.add(current)

        hop = fetcher(current)
        hops.append(hop)

        if hop.error is not None:
            return RedirectResult(
                name=name,
                line=line,
                original_url=url,
                final_url=current,
                classification="TRANSIENT_FAILURE",
                recommendation="HOLD_DO_NOT_REMOVE",
                observation_date=obs_date,
                hops=hops,
                note=f"Single request failure ({hop.error}); never remove solely on automated failure.",
            )

        status = hop.status or 0
        if status in (301, 302, 303, 307, 308) and hop.location:
            redirect_codes.append(status)
            next_url = urllib.parse.urljoin(current, hop.location)
            current = next_url
            continue

        if _looks_like_login_wall(current, status, hop.title):
            return RedirectResult(
                name=name,
                line=line,
                original_url=url,
                final_url=current,
                classification="LOGIN_WALL",
                recommendation="HOLD_MANUAL_REVIEW",
                observation_date=obs_date,
                hops=hops,
                note="Destination appears gated by authentication/login wall.",
            )

        if status in (429, 500, 502, 503, 504):
            return RedirectResult(
                name=name,
                line=line,
                original_url=url,
                final_url=current,
                classification="TRANSIENT_FAILURE",
                recommendation="HOLD_DO_NOT_REMOVE",
                observation_date=obs_date,
                hops=hops,
                note=f"Transient HTTP {status}; retry or inspect manually before changing catalogue.",
            )

        if 200 <= status < 300:
            if not redirect_codes:
                return RedirectResult(
                    name=name,
                    line=line,
                    original_url=url,
                    final_url=current,
                    classification="DIRECT_OK",
                    recommendation="KEEP",
                    observation_date=obs_date,
                    hops=hops,
                    note=f"Direct HTTP {status} with zero redirects.",
                )
            if all(code in (301, 308) for code in redirect_codes):
                return RedirectResult(
                    name=name,
                    line=line,
                    original_url=url,
                    final_url=current,
                    classification="MOVED_RESOURCE",
                    recommendation="PROPOSE_UPDATE_AFTER_REVIEW",
                    observation_date=obs_date,
                    hops=hops,
                    note=(
                        f"Permanent redirect ({'->'.join(map(str, redirect_codes))}->200) "
                        f"to {current} observed on {obs_date}."
                    ),
                )
            return RedirectResult(
                name=name,
                line=line,
                original_url=url,
                final_url=current,
                classification="TEMPORARY_REDIRECT",
                recommendation="KEEP_MONITOR",
                observation_date=obs_date,
                hops=hops,
                note=f"Temporary redirect ({'->'.join(map(str, redirect_codes))}->{status}); keep original URL.",
            )

        return RedirectResult(
            name=name,
            line=line,
            original_url=url,
            final_url=current,
            classification=f"HTTP_{status}",
            recommendation="HOLD_MANUAL_REVIEW",
            observation_date=obs_date,
            hops=hops,
            note=f"Non-2xx status {status}; requires manual inspection.",
        )

    return RedirectResult(
        name=name,
        line=line,
        original_url=url,
        final_url=current,
        classification="REDIRECT_BUDGET_EXCEEDED",
        recommendation="HOLD_MANUAL_REVIEW",
        observation_date=obs_date,
        hops=hops,
        note=f"Exceeded bounded request budget of {max_hops} redirects.",
    )


def inspect_readme(
    readme: Optional[Path] = None,
    rev: Optional[str] = None,
    live: bool = False,
    timeout: float = DEFAULT_TIMEOUT,
    max_hops: int = DEFAULT_MAX_HOPS,
) -> Dict[str, Any]:
    """Parse ### Food & Drink and report selected entries (optionally probing live)."""
    text = read_readme_text(readme=readme, rev=rev)
    section = parse_section(text, SECTION_NAME)
    entries = select_entries(section, SELECTED_ENTRIES)
    obs_date = datetime.now(timezone.utc).date().isoformat()

    results = []
    for entry in entries:
        if live:
            res = verify_redirect_chain(
                name=entry.name,
                line=entry.line,
                url=entry.url,
                fetcher=lambda u: live_fetch(u, timeout=timeout),
                max_hops=max_hops,
                observation_date=obs_date,
            )
            results.append(res.as_dict())
        else:
            results.append(
                {
                    "name": entry.name,
                    "line": entry.line,
                    "original_url": entry.url,
                    "final_url": entry.url,
                    "classification": "PARSED_OFFLINE",
                    "recommendation": "RUN_WITH_LIVE_OR_FIXTURE",
                    "observation_date": obs_date,
                }
            )
    return {
        "task": TASK_ID,
        "section": SECTION_NAME,
        "section_line": section.line,
        "source_rev": rev or "working-tree",
        "selected_entries": results,
    }


def _run_loopback_http_smoke() -> None:
    """Verify real urllib transport against an offline 127.0.0.1 loopback server."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            if self.path == "/ok":
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"<title>OK</title>")
            elif self.path == "/moved":
                self.send_response(301)
                self.send_header("Location", "/dest")
                self.end_headers()
            elif self.path == "/dest":
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"<title>Moved Target</title>")
            elif self.path == "/loop-a":
                self.send_response(302)
                self.send_header("Location", "/loop-b")
                self.end_headers()
            elif self.path == "/loop-b":
                self.send_response(302)
                self.send_header("Location", "/loop-a")
                self.end_headers()
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, format, *args):  # noqa: A002
            return

    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{port}"
        r_ok = verify_redirect_chain("LoopOK", 1, f"{base}/ok", lambda u: live_fetch(u, timeout=2))
        assert r_ok.classification == "DIRECT_OK", r_ok
        r_mov = verify_redirect_chain("LoopMoved", 2, f"{base}/moved", lambda u: live_fetch(u, timeout=2))
        assert r_mov.classification == "MOVED_RESOURCE", r_mov
        assert r_mov.final_url == f"{base}/dest", r_mov
        r_loop = verify_redirect_chain("LoopCycle", 3, f"{base}/loop-a", lambda u: live_fetch(u, timeout=2))
        assert r_loop.classification == "REDIRECT_LOOP", r_loop
    finally:
        server.shutdown()
        server.server_close()


class SelfTestSuite(unittest.TestCase):
    def test_fixture_cases(self) -> None:
        payload = json.loads((FIXTURE_DIR / "cases.json").read_text(encoding="utf-8"))
        obs_date = payload["observation_date"]
        max_hops = payload["max_hops"]
        for case in payload["cases"]:
            with self.subTest(case=case["id"]):
                res = verify_redirect_chain(
                    name=case["name"],
                    line=case["line"],
                    url=case["url"],
                    fetcher=make_fixture_fetcher(case["responses"]),
                    max_hops=max_hops,
                    observation_date=obs_date,
                )
                self.assertEqual(res.classification, case["expected_classification"])
                self.assertEqual(res.final_url, case["expected_final_url"])
                self.assertEqual(res.recommendation, case["expected_recommendation"])
                self.assertEqual(res.observation_date, obs_date)

    def test_scoped_fixture_section_preserves_line_numbers(self) -> None:
        text = (FIXTURE_DIR / "food_and_drink.md").read_text(encoding="utf-8")
        section = parse_section(text, SECTION_NAME)
        entries = select_entries(section, SELECTED_ENTRIES)
        self.assertEqual([e.line for e in entries], [4, 5, 6])
        self.assertEqual(
            [e.url for e in entries],
            [
                "https://baconmockup.com/",
                "https://calorieninjas.com/api",
                "https://chompthis.com/api/",
            ],
        )

    def test_live_readme_contains_selected_entries(self) -> None:
        readme_path = Path(__file__).resolve().parents[2] / "README.md"
        if not readme_path.exists():
            self.skipTest("Repository README.md not present")
        report = inspect_readme(readme=readme_path, live=False)
        names = [item["name"] for item in report["selected_entries"]]
        self.assertEqual(names, SELECTED_ENTRIES)
        for item in report["selected_entries"]:
            self.assertGreater(item["line"], 1380)

    def test_local_loopback_transport(self) -> None:
        _run_loopback_http_smoke()


def run_self_test() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SelfTestSuite)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="R02-T032 Redirect verification checker")
    parser.add_argument("--self-test", action="store_true", help="Run offline unit tests and loopback checks")
    parser.add_argument("--readme", type=Path, default=None, help="Path to README.md")
    parser.add_argument("--rev", type=str, default=None, help="Git revision to read README.md from")
    parser.add_argument("--live", action="store_true", help="Probe only the 3 selected entries live sequentially")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="Per-request timeout in seconds")
    parser.add_argument("--max-hops", type=int, default=DEFAULT_MAX_HOPS, help="Maximum redirect hops")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    report = inspect_readme(
        readme=args.readme,
        rev=args.rev,
        live=args.live,
        timeout=args.timeout,
        max_hops=args.max_hops,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{TASK_ID} — ### {report['section']} (line {report['section_line']})")
        for item in report["selected_entries"]:
            print(
                f"  L{item['line']} {item['name']}: {item['classification']} | "
                f"{item['original_url']} -> {item['final_url']} | "
                f"rec={item['recommendation']} ({item['observation_date']})"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
