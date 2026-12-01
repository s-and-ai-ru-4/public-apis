#!/usr/bin/env python3
"""R02-T027 - Classify failures correctly: Machine Learning [README.md].

Probes a link and classifies the outcome using distinct labels:

==================  ==========================================  ===========================
Label               Meaning                                     Recommendation
==================  ==========================================  ===========================
OK                  2xx (after redirects)                        KEEP
NOT_FOUND           404 / 410                                    KEEP (manual check needed)
RATE_LIMITED        429                                          KEEP - retry later
FORBIDDEN           403 (often bot protection)                   KEEP - check in a browser
CLIENT_ERROR        any other 4xx                                KEEP - check manually
SERVER_ERROR        5xx                                          KEEP - retry later
TIMEOUT             no answer within the timeout                 KEEP - retry later
DNS_FAILURE         host name does not resolve                   KEEP - check manually
CONNECTION_ERROR    refused / reset / TLS failure                KEEP - retry later
==================  ==========================================  ===========================

``HEAD`` is tried first; when the server answers 405 or 501 (HEAD not
supported), the probe falls back to ``GET`` and records ``get_fallback: true``.

Only a missing resource that a person has confirmed (``confirmed_missing: true``
with non-empty ``evidence`` in ``manual.json``) is recommended for removal. A
single automated failure -- of any kind -- never removes a link.

Usage::

    python3 tools/course_checks/r02-t027.py --self-test
    python3 tools/course_checks/r02-t027.py [--readme PATH | --rev COMMIT]
    python3 tools/course_checks/r02-t027.py --live [--manual work/R02-T027/manual.json]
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

TASK = "r02-t027"
CATEGORY = "Machine Learning"
SELECTED = ["AI Economics Tools", "AI For Thai", "AI Stupid Level"]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / TASK
DEFAULT_MANUAL = cat.REPO_ROOT / "work" / "R02-T027" / "manual.json"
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
            headers={"User-Agent": "course-check/1.0"},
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
    """Probe URL using HEAD first, falling back to GET on 405 or 501."""
    attempts = []
    for method in ("HEAD", "GET"):
        try:
            code = transport(method, url, timeout)
        except Exception as exc:  # noqa: BLE001 - every failure is classified
            label = label_exception(exc)
            attempts.append({"method": method, "error": f"{type(exc).__name__}: {exc}", "label": label})
            return {
                "url": url,
                "label": label,
                "attempts": attempts,
                "get_fallback": method == "GET",
            }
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
        return "REMOVE (manually confirmed missing: " + str(manual["evidence"]) + ")"
    advice = {
        "OK": "KEEP",
        "NOT_FOUND": "KEEP - possible missing resource; needs manual confirmation before any removal",
        "RATE_LIMITED": "KEEP - rate limited; retry later",
        "FORBIDDEN": "KEEP - access refused (often bot protection); check in a browser",
        "CLIENT_ERROR": "KEEP - check manually",
        "SERVER_ERROR": "KEEP - server error; retry later",
        "TIMEOUT": "KEEP - timed out; retry later",
        "DNS_FAILURE": "KEEP - host did not resolve from this network; check manually",
        "CONNECTION_ERROR": "KEEP - connection failed; retry later",
    }
    return advice[label]


def load_manual(path: Optional[Path]) -> Dict[str, Dict[str, object]]:
    if path is None or not path.exists():
        return {}
    return {m["name"]: m for m in json.loads(path.read_text(encoding="utf-8"))}


def _error_from_key(kind: str) -> BaseException:
    if kind == "timeout":
        return urllib.error.URLError(socket.timeout("timed out"))
    if kind == "dns":
        return urllib.error.URLError(socket.gaierror(-2, "Name or service not known"))
    if kind == "refused":
        return urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
    raise ValueError(f"unknown error fixture kind: {kind}")


def scripted_from_cases(cases: List[Dict[str, object]]) -> Transport:
    by_url = {str(c["url"]): c for c in cases}

    def send(method: str, url: str, timeout: float) -> int:
        c = by_url[url]
        if "error" in c:
            raise _error_from_key(str(c["error"]))
        key = method.lower()
        return int(c[key])  # type: ignore[arg-type]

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
        elif self.path == "/nohead501" and head:
            code = 501
        elif self.path in ("/nohead", "/nohead501", "/slow"):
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
    cases = json.loads((FIXTURES / "cases.json").read_text(encoding="utf-8"))
    manual_rows = load_manual(FIXTURES / "manual.json")
    checks = []

    def check(label: str, cond: bool) -> None:
        checks.append((label, bool(cond)))

    # 1. Scripted fixture cases
    transport = scripted_from_cases(cases)
    got = {}
    for c in cases:
        res = probe(str(c["url"]), transport, timeout=1.0)
        got[str(c["id"])] = res
        check(
            f"fixture {c['id']} -> {c['expected_label']} (fallback={c['expected_get_fallback']})",
            res["label"] == c["expected_label"]
            and res["get_fallback"] is c["expected_get_fallback"]
            and recommend(res).startswith(str(c["expected_recommendation_prefix"])),
        )

    distinct_required = [got[k]["label"] for k in ("u200", "u404", "u429", "utimeout")]
    check(
        "200, 404, 429, and timeout fixtures produce distinct labels",
        len(set(distinct_required)) == 4,
    )
    check(
        "HEAD-405/GET-200 records both HEAD 405 and GET 200 attempts",
        got["u405"]["attempts"][0]["status"] == 405
        and got["u405"]["attempts"][1]["method"] == "GET"
        and got["u405"]["attempts"][1]["status"] == 200,
    )

    # 2. Real urllib through loopback server (no internet)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        socket.create_connection(server.server_address, timeout=0.5).close()
        loopback = True
    except OSError:
        loopback = False
        print("SKIP  loopback server checks (127.0.0.1 unreachable)")
    if loopback:
        t = urllib_transport(use_env_proxy=False)
        want = {
            "/ok": "OK",
            "/missing": "NOT_FOUND",
            "/gone": "NOT_FOUND",
            "/limited": "RATE_LIMITED",
            "/nohead": "OK",
            "/nohead501": "OK",
            "/slow": "TIMEOUT",
            "/forbidden": "FORBIDDEN",
            "/broken": "SERVER_ERROR",
        }
        loop_res = {p: probe(base + p, t, timeout=0.4) for p in want}
        for path, label in want.items():
            check(f"loopback {path} -> {label}", loop_res[path]["label"] == label)
        check("loopback HEAD 405 used GET fallback", loop_res["/nohead"]["get_fallback"] is True)
        check("loopback HEAD 501 used GET fallback", loop_res["/nohead501"]["get_fallback"] is True)
    server.shutdown()

    # 3. Removal policy
    check(
        "automated 404 alone is NOT recommended for removal",
        recommend(got["u404"]).startswith("KEEP"),
    )
    check(
        "every automated failure label recommends KEEP",
        all(recommend(v).startswith("KEEP") for v in got.values()),
    )
    check(
        "unconfirmed manual entry stays KEEP",
        recommend(got["u404"], manual_rows["Unconfirmed Fixture"]).startswith("KEEP"),
    )
    check(
        "confirmed manual entry without evidence stays KEEP",
        recommend(got["u404"], manual_rows["Missing Evidence Fixture"]).startswith("KEEP"),
    )
    check(
        "manually confirmed missing resource with evidence recommends REMOVE",
        recommend(got["u404"], manual_rows["Confirmed Missing Fixture"]).startswith("REMOVE"),
    )

    # 4. Real README check
    try:
        names = {e.name for e in cat.find_section(cat.read_text(), CATEGORY).entries}
        check("real README: selected Machine Learning entries present", all(n in names for n in SELECTED))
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
