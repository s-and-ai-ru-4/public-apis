#!/usr/bin/env python3
"""R02-T054 - Classify failures correctly: Art & Design [README.md].

Distinguishes timeout, 403/429, missing resource (404/410), DNS failure,
connection/TLS error, 5xx, and success (2xx). Uses GET fallback whenever HEAD
returns 405 or 501 (HEAD unsupported).

Only a manually confirmed missing resource (``confirmed_missing: true`` with
evidence in ``manual.json``) is recommended for removal; no link is ever
removed solely because a single automated request failed.

Usage::

    python3 tools/course_checks/r02-t054.py --self-test
    python3 tools/course_checks/r02-t054.py --live [--manual work/R02-T054/manual.json]
    python3 tools/course_checks/r02-t054.py [--readme PATH | --rev COMMIT]
"""

from __future__ import annotations

import argparse
import http.server
import json
import socket
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue as cat  # noqa: E402

TASK = "r02-t054"
CATEGORY = "Art & Design"
SELECTED = ["3DTexel", "Améthyste", "Art Institute of Chicago"]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / TASK
DEFAULT_MANUAL = cat.REPO_ROOT / "work" / "R02-T054" / "manual.json"
HEAD_UNSUPPORTED = (405, 501)

LABELS = (
    "OK",
    "NOT_FOUND",
    "RATE_LIMITED",
    "FORBIDDEN",
    "CLIENT_ERROR",
    "SERVER_ERROR",
    "TIMEOUT",
    "DNS_FAILURE",
    "CONNECTION_ERROR",
)

Transport = Callable[[str, str, float], int]


def urllib_transport(use_env_proxy: bool = True) -> Transport:
    handlers = [] if use_env_proxy else [urllib.request.ProxyHandler({})]
    opener = urllib.request.build_opener(*handlers)

    def send(method: str, url: str, timeout: float) -> int:
        req = urllib.request.Request(
            url,
            method=method,
            headers={"User-Agent": "Mozilla/5.0 public-apis-course-check/1.0"},
        )
        try:
            with opener.open(req, timeout=timeout) as resp:
                return resp.status
        except urllib.error.HTTPError as exc:
            return exc.code

    return send


def label_status(code: int) -> str:
    if 200 <= code < 300:
        return "OK"
    if code in (404, 410):
        return "NOT_FOUND"
    if code == 429:
        return "RATE_LIMITED"
    if code == 403:
        return "FORBIDDEN"
    if 400 <= code < 500:
        return "CLIENT_ERROR"
    if code >= 500:
        return "SERVER_ERROR"
    return "CLIENT_ERROR"


def label_exception(exc: BaseException) -> str:
    reason = getattr(exc, "reason", exc)
    if isinstance(reason, (socket.timeout, TimeoutError)) or "timed out" in str(reason).lower():
        return "TIMEOUT"
    if isinstance(reason, socket.gaierror):
        return "DNS_FAILURE"
    if isinstance(reason, (ConnectionError, ssl.SSLError, OSError)):
        return "CONNECTION_ERROR"
    return "CONNECTION_ERROR"


def probe(url: str, transport: Transport, timeout: float = 10.0) -> Dict[str, object]:
    """Probe URL using HEAD first, falling back to GET when HEAD is unsupported."""
    attempts: List[Dict[str, object]] = []
    for method in ("HEAD", "GET"):
        try:
            code = transport(method, url, timeout)
        except Exception as exc:  # noqa: BLE001
            label = label_exception(exc)
            attempts.append({"method": method, "error": f"{type(exc).__name__}: {exc}", "label": label})
            return {"url": url, "label": label, "attempts": attempts, "get_fallback": method == "GET"}
        attempts.append({"method": method, "status": code})
        if method == "HEAD" and code in HEAD_UNSUPPORTED:
            continue
        return {
            "url": url,
            "label": label_status(code),
            "status": code,
            "attempts": attempts,
            "get_fallback": method == "GET",
        }
    raise AssertionError("unreachable")  # pragma: no cover


def recommend(result: Dict[str, object], manual: Optional[Dict[str, object]] = None) -> str:
    label = str(result["label"])
    if manual and manual.get("confirmed_missing") is True and str(manual.get("evidence", "")).strip():
        return f"REMOVE (manually confirmed missing: {manual['evidence']})"
    advice = {
        "OK": "KEEP",
        "NOT_FOUND": "KEEP - possible missing resource; needs manual confirmation before removal",
        "RATE_LIMITED": "KEEP - rate limited (429); retry later",
        "FORBIDDEN": "KEEP - access refused (403, often bot protection); verify in browser",
        "CLIENT_ERROR": "KEEP - check manually",
        "SERVER_ERROR": "KEEP - server error (5xx); retry later",
        "TIMEOUT": "KEEP - timed out; retry later",
        "DNS_FAILURE": "KEEP - DNS resolution failed; check manually",
        "CONNECTION_ERROR": "KEEP - connection/TLS error; retry later",
    }
    return advice[label]


def load_manual(path: Optional[Path]) -> Dict[str, Dict[str, object]]:
    if path is None or not path.exists():
        return {}
    return {m["name"]: m for m in json.loads(path.read_text(encoding="utf-8"))}


def scripted_from_fixture(path: Path) -> Transport:
    data = json.loads(path.read_text(encoding="utf-8"))

    def send(method: str, url: str, timeout: float) -> int:
        spec = data[url]
        val = spec.get(method, spec.get("*"))
        if isinstance(val, int):
            return val
        if val == "TIMEOUT":
            raise urllib.error.URLError(socket.timeout("timed out"))
        if val == "DNS_FAILURE":
            raise urllib.error.URLError(socket.gaierror(-2, "Name or service not known"))
        if val == "CONNECTION_REFUSED":
            raise urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
        raise ValueError(f"Unknown fixture spec: {val}")

    return send


class _Handler(http.server.BaseHTTPRequestHandler):
    routes = {
        "/ok": 200,
        "/missing": 404,
        "/gone": 410,
        "/limited": 429,
        "/forbidden": 403,
        "/broken": 503,
    }

    def _reply(self, head: bool) -> None:
        if self.path == "/slow":
            time.sleep(1.2)
        if self.path == "/nohead" and head:
            code = 405
        elif self.path in ("/nohead", "/slow"):
            code = 200
        else:
            code = self.routes.get(self.path, 404)
        self.send_response(code)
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

    t_script = scripted_from_fixture(FIXTURES / "responses.json")
    manual_fx = load_manual(FIXTURES / "manual.json")
    keys = ("u200", "u404", "u429", "u405", "utimeout", "udns", "u403", "u503", "urefused")
    got = {k: probe(k, t_script, timeout=1.0) for k in keys}
    lab = {k: v["label"] for k, v in got.items()}

    check("200 -> OK", lab["u200"] == "OK")
    check("404 -> NOT_FOUND", lab["u404"] == "NOT_FOUND")
    check("429 -> RATE_LIMITED", lab["u429"] == "RATE_LIMITED")
    check("HEAD 405 / GET 200 -> OK via GET fallback", lab["u405"] == "OK" and got["u405"]["get_fallback"] is True)
    check("timeout -> TIMEOUT", lab["utimeout"] == "TIMEOUT")
    check("DNS failure -> DNS_FAILURE", lab["udns"] == "DNS_FAILURE")
    check("403 -> FORBIDDEN", lab["u403"] == "FORBIDDEN")
    check("503 -> SERVER_ERROR", lab["u503"] == "SERVER_ERROR")
    check("connection refused -> CONNECTION_ERROR", lab["urefused"] == "CONNECTION_ERROR")

    required_labels = [lab[k] for k in ("u200", "u404", "u429", "utimeout")]
    check("200, 404, 429, and timeout fixtures produce distinct labels", len(set(required_labels)) == 4)
    check(
        "HEAD-405/GET-200 records both HEAD 405 and GET 200 attempts",
        got["u405"]["attempts"][0]["status"] == 405 and got["u405"]["attempts"][1]["method"] == "GET",
    )

    # Loopback HTTP server test (offline, 127.0.0.1)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        t_http = urllib_transport(use_env_proxy=False)
        live = {
            p: probe(base + p, t_http, timeout=0.4)
            for p in ("/ok", "/missing", "/gone", "/limited", "/nohead", "/slow", "/forbidden", "/broken")
        }
        want = {
            "/ok": "OK",
            "/missing": "NOT_FOUND",
            "/gone": "NOT_FOUND",
            "/limited": "RATE_LIMITED",
            "/nohead": "OK",
            "/slow": "TIMEOUT",
            "/forbidden": "FORBIDDEN",
            "/broken": "SERVER_ERROR",
        }
        for path, expected_label in want.items():
            check(f"loopback {path} -> {expected_label}", live[path]["label"] == expected_label)
        check("loopback HEAD 405 used GET fallback", live["/nohead"]["get_fallback"] is True)
    finally:
        server.shutdown()

    # Removal policy assertions
    check("automated 404 alone recommends KEEP", recommend(got["u404"]).startswith("KEEP"))
    check("every automated failure label recommends KEEP", all(recommend(v).startswith("KEEP") for v in got.values()))
    check(
        "unconfirmed manual entry recommends KEEP",
        recommend(got["u404"], manual_fx["Unconfirmed Missing"]).startswith("KEEP"),
    )
    check(
        "manually confirmed missing resource with evidence recommends REMOVE",
        recommend(got["u404"], manual_fx["Confirmed Missing"]).startswith("REMOVE"),
    )

    try:
        names = {e.name for e in cat.find_section(cat.read_text(), CATEGORY).entries}
        check("real README: selected Art & Design entries present", all(n in names for n in SELECTED))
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
    p.add_argument("--timeout", type=float, default=10.0)
    p.add_argument("--manual", type=Path, default=DEFAULT_MANUAL)
    p.add_argument("--readme")
    p.add_argument("--rev")
    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    entries = targets(cat.read_text(a.readme, a.rev))
    manual = load_manual(a.manual)
    if not a.live:
        for e in entries:
            print(f"L{e.line}  {e.name}  {e.url}")
        return 0
    t = urllib_transport()
    results = []
    for e in entries:
        r = probe(e.url, t, a.timeout)
        r.update({
            "name": e.name,
            "line": e.line,
            "checked": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "recommendation": recommend(r, manual.get(e.name)),
        })
        results.append(r)
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
