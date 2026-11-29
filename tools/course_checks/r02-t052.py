#!/usr/bin/env python3
"""R02-T052 - Detect probable duplicates: Anti-Malware [README.md].

Groups exact duplicate URLs and conservative URL-normalization matches within
the ``Anti-Malware`` section while keeping query parameters and meaningful
fragments distinct.

Conservative normalization rules:
* Lowercase scheme and host.
* Strip default ports (``:80`` for http, ``:443`` for https).
* Strip a redundant trailing ``/`` on non-empty paths (and normalize root ``/``).
* Preserve query strings (sorted or raw) and meaningful ``#fragment`` anchors
  so distinct query-dependent resources and distinct anchors are NEVER merged.

Deletion policy:
* Every proposed deletion requires a manually reviewed pair in ``reviews.json``
  with ``confirmed_duplicate: true``, ``source_url``, and ``rationale``.
* Unreviewed duplicate pairs are flagged ``REVIEW_PAIR`` and never auto-deleted.
* No link is ever removed solely because an automated request failed.

Usage::

    python3 tools/course_checks/r02-t052.py --self-test
    python3 tools/course_checks/r02-t052.py [--readme PATH | --rev COMMIT]
        [--reviews work/R02-T052/reviews.json] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlsplit, urlunsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue as cat  # noqa: E402

TASK = "r02-t052"
CATEGORY = "Anti-Malware"
SELECTED = [
    "AbuseIPDB",
    "AlienVault Open Threat Exchange (OTX)",
    "CAPEsandbox",
]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / TASK
DEFAULT_REVIEWS = cat.REPO_ROOT / "work" / "R02-T052" / "reviews.json"


def conservative_normalize(url: str) -> str:
    """Normalize scheme/host/default-port/trailing-slash while keeping query and fragment."""
    parts = urlsplit(url.strip())
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower()
    port = parts.port
    if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        port = None
    netloc = f"{host}:{port}" if port else host
    path = parts.path or "/"
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    # Keep query and meaningful fragment intact so distinct resources are never merged.
    return urlunsplit((scheme, netloc, path, parts.query, parts.fragment))


def base_without_query_fragment(url: str) -> str:
    """Return normalized scheme+netloc+path without query or fragment."""
    parts = urlsplit(conservative_normalize(url))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def load_reviews(path: Optional[Path]) -> List[Dict[str, object]]:
    if path is None or not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def _review_index(reviews: List[Dict[str, object]]) -> Dict[Tuple[str, str], Dict[str, object]]:
    idx: Dict[Tuple[str, str], Dict[str, object]] = {}
    for r in reviews:
        a = str(r.get("keep_name", "")).strip()
        b = str(r.get("delete_name", "")).strip()
        if a and b:
            idx[(a, b)] = r
            idx[(b, a)] = r
    return idx


def analyse(
    text: str,
    category: str = CATEGORY,
    selected: Optional[List[str]] = None,
    reviews: Optional[List[Dict[str, object]]] = None,
) -> Dict[str, object]:
    section = cat.find_section(text, category)
    by_exact: Dict[str, List[cat.Entry]] = defaultdict(list)
    by_norm: Dict[str, List[cat.Entry]] = defaultdict(list)
    by_base: Dict[str, List[cat.Entry]] = defaultdict(list)

    for e in section.entries:
        if not e.url:
            continue
        by_exact[e.url].append(e)
        by_norm[conservative_normalize(e.url)].append(e)
        by_base[base_without_query_fragment(e.url)].append(e)

    rev_map = _review_index(reviews or [])

    exact_groups = []
    for raw_url, items in by_exact.items():
        if len(items) > 1:
            exact_groups.append({
                "kind": "EXACT_DUPLICATE",
                "key": raw_url,
                "entries": [{"line": x.line, "name": x.name, "url": x.url} for x in items],
            })

    norm_groups = []
    proposed_deletions = []
    for norm_url, items in by_norm.items():
        if len(items) > 1:
            raw_set = {x.url for x in items}
            kind = "EXACT_DUPLICATE" if len(raw_set) == 1 else "NORMALIZED_DUPLICATE"
            names = [x.name for x in items]
            review = None
            if len(items) >= 2:
                review = rev_map.get((names[0], names[1]))
            confirmed = bool(
                review
                and review.get("confirmed_duplicate") is True
                and str(review.get("rationale", "")).strip()
                and str(review.get("source_url", "")).strip()
            )
            action = "PROPOSE_DELETE" if confirmed else "REVIEW_PAIR"
            group_obj = {
                "kind": kind,
                "normalized_url": norm_url,
                "action": action,
                "entries": [{"line": x.line, "name": x.name, "url": x.url} for x in items],
            }
            if confirmed and review:
                group_obj["review"] = {
                    "keep_name": review["keep_name"],
                    "delete_name": review["delete_name"],
                    "rationale": review["rationale"],
                    "source_url": review["source_url"],
                }
                proposed_deletions.append(group_obj["review"])
            norm_groups.append(group_obj)

    distinct_variants = []
    for base_url, items in by_base.items():
        norm_keys = {conservative_normalize(x.url) for x in items}
        if len(items) > 1 and len(norm_keys) > 1:
            distinct_variants.append({
                "kind": "DISTINCT_QUERY_OR_FRAGMENT",
                "base_url": base_url,
                "merged": False,
                "entries": [{"line": x.line, "name": x.name, "url": x.url} for x in items],
            })

    sel_rows = []
    norm_lookup = {k: v for k, v in by_norm.items()}
    for name in selected or []:
        match = next((e for e in section.entries if e.name == name), None)
        if match is None:
            sel_rows.append({"name": name, "line": None, "status": "NOT_FOUND"})
            continue
        nk = conservative_normalize(match.url)
        group_size = len(norm_lookup.get(nk, []))
        sel_rows.append({
            "name": match.name,
            "line": match.line,
            "url": match.url,
            "normalized_url": nk,
            "status": "DUPLICATE_GROUP" if group_size > 1 else "UNIQUE",
        })

    return {
        "task": TASK,
        "category": category,
        "heading_line": section.line,
        "entry_count": len(section.entries),
        "selected": sel_rows,
        "exact_duplicates": exact_groups,
        "normalized_duplicates": norm_groups,
        "distinct_variants": distinct_variants,
        "proposed_deletions": proposed_deletions,
    }


def render(res: Dict[str, object]) -> str:
    out = [
        f"# {TASK}: duplicate detection - {res['category']}",
        "",
        f"Section heading at line {res['heading_line']}, {res['entry_count']} entries.",
        "",
        "## Selected entries",
        "",
        cat.markdown_table(
            ["Line", "API", "URL", "Normalized URL", "Status"],
            [
                [r.get("line", "-"), r["name"], r.get("url", "-"), r.get("normalized_url", "-"), r["status"]]
                for r in res["selected"]
            ],
        ),
        "",
        "## Duplicate groups (exact and conservative normalization)",
        "",
    ]
    if res["normalized_duplicates"]:
        rows = []
        for g in res["normalized_duplicates"]:
            entries_str = ", ".join(f"L{e['line']} {e['name']} ({e['url']})" for e in g["entries"])
            rows.append([g["kind"], g["normalized_url"], g["action"], entries_str])
        out.append(cat.markdown_table(["Kind", "Normalized URL", "Action", "Entries"], rows))
    else:
        out.append("None.")

    out += ["", "## Distinct query/fragment resources (not merged)", ""]
    if res["distinct_variants"]:
        rows = []
        for d in res["distinct_variants"]:
            entries_str = ", ".join(f"L{e['line']} {e['name']} ({e['url']})" for e in d["entries"])
            rows.append([d["base_url"], "No (kept distinct)", entries_str])
        out.append(cat.markdown_table(["Base URL", "Merged?", "Entries"], rows))
    else:
        out.append("None.")

    out += ["", "## Manually reviewed deletion proposals", ""]
    if res["proposed_deletions"]:
        rows = [
            [p["keep_name"], p["delete_name"], p["rationale"], p["source_url"]]
            for p in res["proposed_deletions"]
        ]
        out.append(cat.markdown_table(["Keep", "Delete", "Rationale", "Source URL"], rows))
    else:
        out.append("None.")
    return "\n".join(out) + "\n"


def self_test() -> int:
    text = (FIXTURES / "duplicates.md").read_text(encoding="utf-8")
    reviews = load_reviews(FIXTURES / "reviews.json")
    res = analyse(text, selected=SELECTED, reviews=reviews)

    checks: List[Tuple[str, bool]] = []

    def check(label: str, cond: bool) -> None:
        checks.append((label, bool(cond)))

    exact_keys = {g["key"] for g in res["exact_duplicates"]}
    check(
        "exact duplicate URL is detected with line numbers",
        "https://example.org/scanner" in exact_keys
        and any(len(g["entries"]) == 2 and g["entries"][0]["line"] != g["entries"][1]["line"] for g in res["exact_duplicates"]),
    )

    norm_by_url = {g["normalized_url"]: g for g in res["normalized_duplicates"]}
    check(
        "conservative normalization groups case/port/trailing-slash equivalents",
        "https://docs.example.org/api" in norm_by_url
        and norm_by_url["https://docs.example.org/api"]["kind"] == "NORMALIZED_DUPLICATE",
    )

    check(
        "reviewed duplicate pair proposes deletion with rationale and source_url",
        norm_by_url["https://example.org/scanner"]["action"] == "PROPOSE_DELETE"
        and len(res["proposed_deletions"]) == 1
        and res["proposed_deletions"][0]["delete_name"] == "Scanner Mirror",
    )

    check(
        "unreviewed duplicate pair stays REVIEW_PAIR and is not proposed for deletion",
        norm_by_url["https://docs.example.org/api"]["action"] == "REVIEW_PAIR",
    )

    distinct_bases = {d["base_url"]: d for d in res["distinct_variants"]}
    check(
        "distinct query parameters (?mode=hash vs ?mode=url) are NOT merged",
        "https://query.example.org/check" in distinct_bases
        and "https://query.example.org/check" not in norm_by_url
        and distinct_bases["https://query.example.org/check"]["merged"] is False,
    )
    check(
        "distinct meaningful fragments (#v1-auth vs #v2-scan) are NOT merged",
        "https://anchor.example.org/docs" in distinct_bases
        and "https://anchor.example.org/docs" not in norm_by_url
        and distinct_bases["https://anchor.example.org/docs"]["merged"] is False,
    )

    try:
        real = analyse(cat.read_text(), selected=SELECTED)
        check(
            "real README: selected Anti-Malware entries are present and UNIQUE",
            all(r["status"] == "UNIQUE" for r in real["selected"])
            and len(real["exact_duplicates"]) == 0
            and len(real["normalized_duplicates"]) == 0,
        )
    except (OSError, KeyError) as exc:
        check(f"real README readable ({exc})", False)

    failed = [label for label, ok in checks if not ok]
    for label, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {label}")
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
    return 1 if failed else 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--readme")
    p.add_argument("--rev")
    p.add_argument("--reviews", type=Path, default=DEFAULT_REVIEWS)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    res = analyse(cat.read_text(a.readme, a.rev), selected=SELECTED, reviews=load_reviews(a.reviews))
    print(json.dumps(res, indent=2, ensure_ascii=False) if a.json else render(res), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
