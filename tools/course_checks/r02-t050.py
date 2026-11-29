#!/usr/bin/env python3
"""R02-T050 - Verify redirects: Anti-Malware [README.md].

Resolves redirect chains with a bounded request budget (``max_hops``) and
distinguishes:
* ``DIRECT_OK``: 2xx with no redirects
* ``MOVED_PERMANENTLY``: 301/308 chain ending in 2xx at a new official URL
* ``MOVED_TEMPORARILY``: 302/303/307 chain ending in 2xx (keep original URL)
* ``REDIRECT_LOOP``: cycle detected or hop budget exceeded
* ``LOGIN_WALL``: redirect to a login/auth/signin path or 401/403 gate
* ``TRANSIENT_FAILURE``: timeout, 429, 5xx, or connection/DNS failure

Uses ``GET`` fallback if ``HEAD`` returns 404/405/501 (e.g. AlienVault OTX).
Never removes a link solely because an automated request failed.

Usage::

    python3 tools/course_checks/r02-t050.py --self-test
    python3 tools/course_checks/r02-t050.py --live [--max-hops 5]
    python3 tools/course_checks/r02-t050.py [--readme PATH | --rev COMMIT]
"""

from __future__ import annotations

import argparse
import http.server
import json
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue as cat  # noqa: E402

TASK = "r02-t050"
CATEGORY = "Anti-Malware"
SELECTED = [
    "AbuseIPDB",
    "AlienVault Open Threat Exchange (OTX)",
    "CAPEsandbox",
]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / TASK
DEFAULT_MAX_HOPS = 5
PERMANENT_REDIRECTS = (301, 308)
TEMPORARY_REDIRECTS = (302, 303, 307)
ALL_REDIRECTS = PERMANENT_REDIRECTS + TEMPORARY_REDIRECTS
HEAD_FALLBACK_CODES = (404, 405, 501)
LOGIN_PATH_RE = re.compile(r"/(login|signin|sign-in|auth|oauth|sso)\b", re.I)

# Transport: (method, url, timeout) -> (status_code, location_header_or_None)
RedirectTransport = Callable[[str, str, float], Tuple[int, Optional[str]]]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def urllib_transport(use_env_proxy: bool = True) -> RedirectTransport:
    handlers: List[object] = [_NoRedirect()]
    if not use_env_proxy:
        handlers.append(urllib.request.ProxyHandler({}))
    opener = urllib.request.build_opener(*handlers)

    def send(method: str, url: str, timeout: float) -> Tuple[int, Optional[str]]:
        req = urllib.request.Request(
            url,
            method=method,
            headers={"User-Agent": "Mozilla/5.0 public-apis-course-check/1.0"},
        )
        try:
            with opener.open(req, timeout=timeout) as resp:
                return resp.status, resp.headers.get("Location")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.headers.get("Location") if exc.headers else None

    return send


def resolve_redirects(
    start_url: str,
    transport: RedirectTransport,
    max_hops: int = DEFAULT_MAX_HOPS,
    timeout: float = 10.0,
    observed_date: Optional[str] = None,
) -> Dict[str, object]:
    """Follow redirects hop-by-hop within a bounded request budget."""
    date_str = observed_date or time.strftime("%Y-%m-%d", time.gmtime())
    chain: List[Dict[str, object]] = []
    visited = {start_url}
    current = start_url
    saw_permanent = False
    saw_temporary = False

    for hop in range(max_hops + 1):
        method = "HEAD"
        try:
            code, loc = transport(method, current, timeout)
            if code in HEAD_FALLBACK_CODES:
                chain.append({"hop": hop, "method": "HEAD", "url": current, "status": code})
                method = "GET"
                code, loc = transport(method, current, timeout)
        except Exception as exc:  # noqa: BLE001
            chain.append({"hop": hop, "method": method, "url": current, "error": f"{type(exc).__name__}: {exc}"})
            return {
                "start_url": start_url,
                "final_url": current,
                "label": "TRANSIENT_FAILURE",
                "hops": hop,
                "observed_date": date_str,
                "chain": chain,
                "recommendation": "KEEP - transient failure during redirect check; retry later",
            }

        chain.append({"hop": hop, "method": method, "url": current, "status": code, "location": loc})

        if code in ALL_REDIRECTS and loc:
            next_url = urljoin(current, loc)
            if LOGIN_PATH_RE.search(urlsplit(next_url).path):
                return {
                    "start_url": start_url,
                    "final_url": next_url,
                    "label": "LOGIN_WALL",
                    "hops": hop + 1,
                    "observed_date": date_str,
                    "chain": chain,
                    "recommendation": "KEEP - redirects to login/authentication gate; verify public docs URL manually",
                }
            if next_url in visited or hop >= max_hops:
                return {
                    "start_url": start_url,
                    "final_url": next_url,
                    "label": "REDIRECT_LOOP",
                    "hops": hop + 1,
                    "observed_date": date_str,
                    "chain": chain,
                    "recommendation": "KEEP - redirect loop or hop budget exceeded; do not auto-remove",
                }
            if code in PERMANENT_REDIRECTS:
                saw_permanent = True
            else:
                saw_temporary = True
            visited.add(next_url)
            current = next_url
            continue

        if 200 <= code < 300:
            if hop == 0:
                label = "DIRECT_OK"
                rec = "KEEP - direct 2xx response"
            elif saw_permanent and not saw_temporary:
                label = "MOVED_PERMANENTLY"
                rec = f"UPDATE_URL -> {current} (observed {date_str})"
            else:
                label = "MOVED_TEMPORARILY"
                rec = f"KEEP - temporary redirect to {current} (observed {date_str})"
            return {
                "start_url": start_url,
                "final_url": current,
                "label": label,
                "hops": hop,
                "observed_date": date_str,
                "chain": chain,
                "recommendation": rec,
            }

        if code in (401, 403):
            return {
                "start_url": start_url,
                "final_url": current,
                "label": "LOGIN_WALL",
                "hops": hop,
                "observed_date": date_str,
                "chain": chain,
                "recommendation": "KEEP - access/login wall (401/403); verify in browser",
            }

        return {
            "start_url": start_url,
            "final_url": current,
            "label": "TRANSIENT_FAILURE",
            "hops": hop,
            "observed_date": date_str,
            "chain": chain,
            "recommendation": f"KEEP - HTTP {code}; single automated check never removes a link",
        }

    return {  # pragma: no cover
        "start_url": start_url,
        "final_url": current,
        "label": "REDIRECT_LOOP",
        "hops": max_hops,
        "observed_date": date_str,
        "chain": chain,
        "recommendation": "KEEP - redirect hop budget exceeded",
    }


def scripted_from_fixture(path: Path) -> RedirectTransport:
    routes = json.loads(path.read_text(encoding="utf-8"))

    def send(method: str, url: str, timeout: float) -> Tuple[int, Optional[str]]:
        spec = routes[url]
        entry = spec.get(method, spec.get("*"))
        if entry == "TIMEOUT":
            raise urllib.error.URLError(socket.timeout("timed out"))
        return int(entry["status"]), entry.get("location")

    return send


class _Handler(http.server.BaseHTTPRequestHandler):
    def _reply(self, head: bool) -> None:
        if self.path == "/slow":
            time.sleep(1.2)
            self.send_response(200)
            self.end_headers()
            return
        if self.path == "/ok":
            self.send_response(200)
        elif self.path == "/head404":
            self.send_response(404 if head else 200)
        elif self.path == "/moved":
            self.send_response(301)
            self.send_header("Location", "/ok")
        elif self.path == "/temp":
            self.send_response(302)
            self.send_header("Location", "/ok")
        elif self.path == "/loop-a":
            self.send_response(302)
            self.send_header("Location", "/loop-b")
        elif self.path == "/loop-b":
            self.send_response(302)
            self.send_header("Location", "/loop-a")
        elif self.path == "/to-login":
            self.send_response(302)
            self.send_header("Location", "/login")
        elif self.path == "/login":
            self.send_response(200)
        else:
            self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self) -> None:  # noqa: N802
        self._reply(True)

    def do_GET(self) -> None:  # noqa: N802
        self._reply(False)

    def log_message(self, *_a) -> None:
        pass


def self_test() -> int:
    checks = []

    def check(label: str, cond: bool) -> None:
        checks.append((label, bool(cond)))

    t_fx = scripted_from_fixture(FIXTURES / "redirects.json")
    r_200 = resolve_redirects("https://fx.test/ok", t_fx, max_hops=5, observed_date="2026-11-30")
    r_301 = resolve_redirects("https://fx.test/old", t_fx, max_hops=5, observed_date="2026-11-30")
    r_302 = resolve_redirects("https://fx.test/temp", t_fx, max_hops=5, observed_date="2026-11-30")
    r_loop = resolve_redirects("https://fx.test/loop-1", t_fx, max_hops=5, observed_date="2026-11-30")
    r_login = resolve_redirects("https://fx.test/gated", t_fx, max_hops=5, observed_date="2026-11-30")
    r_to = resolve_redirects("https://fx.test/timeout", t_fx, max_hops=5, observed_date="2026-11-30")
    r_h404 = resolve_redirects("https://fx.test/head404", t_fx, max_hops=5, observed_date="2026-11-30")

    check("fixture 200 -> DIRECT_OK", r_200["label"] == "DIRECT_OK" and r_200["hops"] == 0)
    check(
        "fixture 301 -> 200 -> MOVED_PERMANENTLY with final_url and observed_date",
        r_301["label"] == "MOVED_PERMANENTLY"
        and r_301["final_url"] == "https://fx.test/new-docs"
        and r_301["observed_date"] == "2026-11-30"
        and "https://fx.test/new-docs" in str(r_301["recommendation"]),
    )
    check("fixture 302 -> 200 -> MOVED_TEMPORARILY", r_302["label"] == "MOVED_TEMPORARILY")
    check("fixture redirect-loop -> REDIRECT_LOOP", r_loop["label"] == "REDIRECT_LOOP")
    check("fixture login redirect -> LOGIN_WALL", r_login["label"] == "LOGIN_WALL")
    check("fixture timeout -> TRANSIENT_FAILURE", r_to["label"] == "TRANSIENT_FAILURE")
    check("fixture HEAD 404 -> GET 200 -> DIRECT_OK", r_h404["label"] == "DIRECT_OK")
    check(
        "no fixture failure recommends removal",
        all("REMOVE" not in str(r["recommendation"]) for r in (r_200, r_301, r_302, r_loop, r_login, r_to)),
    )

    # Loopback HTTP server verification (127.0.0.1)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        t_http = urllib_transport(use_env_proxy=False)
        lb_ok = resolve_redirects(base + "/ok", t_http, max_hops=5, timeout=0.4)
        lb_moved = resolve_redirects(base + "/moved", t_http, max_hops=5, timeout=0.4)
        lb_temp = resolve_redirects(base + "/temp", t_http, max_hops=5, timeout=0.4)
        lb_loop = resolve_redirects(base + "/loop-a", t_http, max_hops=5, timeout=0.4)
        lb_login = resolve_redirects(base + "/to-login", t_http, max_hops=5, timeout=0.4)
        lb_slow = resolve_redirects(base + "/slow", t_http, max_hops=5, timeout=0.4)
        lb_h404 = resolve_redirects(base + "/head404", t_http, max_hops=5, timeout=0.4)

        check("loopback /ok -> DIRECT_OK", lb_ok["label"] == "DIRECT_OK")
        check("loopback 301->200 -> MOVED_PERMANENTLY", lb_moved["label"] == "MOVED_PERMANENTLY" and lb_moved["final_url"] == base + "/ok")
        check("loopback 302->200 -> MOVED_TEMPORARILY", lb_temp["label"] == "MOVED_TEMPORARILY")
        check("loopback loop -> REDIRECT_LOOP", lb_loop["label"] == "REDIRECT_LOOP")
        check("loopback /to-login -> LOGIN_WALL", lb_login["label"] == "LOGIN_WALL")
        check("loopback /slow -> TRANSIENT_FAILURE", lb_slow["label"] == "TRANSIENT_FAILURE")
        check("loopback HEAD 404 -> GET 200 -> DIRECT_OK", lb_h404["label"] == "DIRECT_OK")
    finally:
        server.shutdown()

    try:
        names = {e.name for e in cat.find_section(cat.read_text(), CATEGORY).entries}
        check("real README: selected Anti-Malware entries present", all(n in names for n in SELECTED))
    except (OSError, KeyError) as exc:
        check(f"real README readable ({exc})", False)

    failed = [label for label, ok in checks if not ok]
    for label, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {label}")
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
    return 1 if failed else 0


def targets(text: str) -> List[cat.Entry]:
    section = cat.find_section(text, CATEGORY)
    return [e for e in section.entries if e.name in SELECTED]


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--live", action="store_true")
    p.add_argument("--max-hops", type=int, default=DEFAULT_MAX_HOPS)
    p.add_argument("--timeout", type=float, default=10.0)
    p.add_argument("--readme")
    p.add_argument("--rev")
    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    entries = targets(cat.read_text(a.readme, a.rev))
    if not a.live:
        for e in entries:
            print(f"L{e.line}  {e.name}  {e.url}")
        return 0
    t = urllib_transport()
    results = []
    for e in entries:
        r = resolve_redirects(e.url, t, max_hops=a.max_hops, timeout=a.timeout)
        r.update({"name": e.name, "line": e.line})
        results.append(r)
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
