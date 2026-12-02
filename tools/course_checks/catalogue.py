"""Shared standard-library parser and helpers for R02 course checks.

Reads ``README.md`` from disk or from a pinned git revision, extracts scoped
``### <Section>`` Markdown tables, preserves 1-based source line numbers, and
keeps UTF-8 non-English text and Markdown links intact.
"""

from __future__ import annotations

import os
import re
import ssl
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_README = REPO_ROOT / "README.md"
PINNED_COMMIT = "2676ca49d557ef14a0f478311506dae947639028"

AUTH_VALUES = ("apiKey", "OAuth", "X-Mashape-Key", "User-Agent", "No")
HTTPS_VALUES = ("Yes", "No")
CORS_VALUES = ("Yes", "No", "Unknown")
MAX_DESCRIPTION = 100

LINK_RE = re.compile(r"^\[(.+)\]\((https?://[^)\s]+)\)$")
INDEX_ITEM_RE = re.compile(r"^\*\s+\[([^\]]+)\]\((#[^)]+)\)")
HEADER_CELLS = ("API", "Description", "Auth", "HTTPS", "CORS")


@dataclass
class Entry:
    """One Markdown table row inside a category section."""

    line: int
    section: str
    raw: str
    name: str = ""
    url: str = ""
    description: str = ""
    auth: str = ""
    https: str = ""
    cors: str = ""
    cells: List[str] = field(default_factory=list)
    parse_errors: List[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.parse_errors

    def as_dict(self) -> Dict[str, object]:
        return {
            "line": self.line,
            "section": self.section,
            "name": self.name,
            "url": self.url,
            "description": self.description,
            "auth": self.auth,
            "https": self.https,
            "cors": self.cors,
            "parse_errors": list(self.parse_errors),
        }


@dataclass
class Section:
    """One ``### <Category>`` section and its parsed rows."""

    title: str
    line: int
    header_line: Optional[int] = None
    separator_line: Optional[int] = None
    entries: List[Entry] = field(default_factory=list)
    raw_lines: List[Tuple[int, str]] = field(default_factory=list)


def make_ssl_context() -> ssl.SSLContext:
    """Return an SSL context using system CA certs when Python lacks a default cafile."""
    paths = ssl.get_default_verify_paths()
    if paths.cafile or paths.capath:
        return ssl.create_default_context()
    for candidate in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
        if os.path.exists(candidate):
            return ssl.create_default_context(cafile=candidate)
    return ssl.create_default_context()


def read_readme_text(readme: Optional[Path] = None, rev: Optional[str] = None) -> str:
    """Load README text from a filesystem path or from ``git show <rev>:README.md``."""
    if rev:
        proc = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "show", f"{rev}:README.md"],
            check=True,
            capture_output=True,
        )
        return proc.stdout.decode("utf-8")
    target = readme if readme is not None else DEFAULT_README
    return Path(target).read_text(encoding="utf-8")


def split_pipe_cells(line: str) -> Optional[List[str]]:
    """Split a Markdown table row into raw cell strings (untrimmed)."""
    stripped = line.rstrip("\r\n")
    if not stripped.startswith("|"):
        return None
    parts = stripped.split("|")
    if stripped.endswith("|"):
        return parts[1:-1]
    return parts[1:]


def is_separator_row(cells: List[str]) -> bool:
    """Return True if all cells look like Markdown table alignment dashes."""
    if not cells:
        return False
    return all(re.fullmatch(r":?-{3,}:?", c.strip()) is not None for c in cells)


def is_header_row(cells: List[str]) -> bool:
    """Return True if the row matches the standard API table header."""
    return tuple(c.strip() for c in cells[:5]) == HEADER_CELLS


def parse_index_categories(text: str) -> List[Tuple[int, str, str]]:
    """Return ``(line_number, title, anchor)`` entries from the ``## Index`` section."""
    items: List[Tuple[int, str, str]] = []
    in_index = False
    for line_no, raw in enumerate(text.splitlines(), start=1):
        if raw.startswith("## "):
            in_index = raw.strip() == "## Index"
            continue
        if not in_index:
            continue
        m = INDEX_ITEM_RE.match(raw.strip())
        if m:
            items.append((line_no, m.group(1), m.group(2)))
    return items


def parse_section(text: str, section_title: str) -> Section:
    """Parse a single ``### <section_title>`` block while preserving 1-based line numbers."""
    lines = text.splitlines()
    start_idx: Optional[int] = None
    for idx, line in enumerate(lines):
        if line.strip() == f"### {section_title}":
            start_idx = idx
            break
    if start_idx is None:
        raise ValueError(f"Section '### {section_title}' not found in README")

    section = Section(title=section_title, line=start_idx + 1)
    for idx in range(start_idx + 1, len(lines)):
        line_no = idx + 1
        raw = lines[idx]
        if raw.startswith("### ") or raw.startswith("## "):
            break
        section.raw_lines.append((line_no, raw))
        stripped = raw.strip()
        if not stripped or stripped.startswith("**[") or stripped.startswith("<br"):
            continue
        if stripped.startswith("API | Description"):
            section.header_line = line_no
            continue
        cells = split_pipe_cells(stripped)
        if cells is None:
            continue
        if is_header_row(cells):
            section.header_line = line_no
            continue
        if is_separator_row(cells):
            section.separator_line = line_no
            continue

        entry = Entry(line=line_no, section=section_title, raw=raw, cells=cells)
        if len(cells) != 5:
            entry.parse_errors.append(
                f"Expected 5 table columns, found {len(cells)}"
            )
        if len(cells) >= 1:
            api_cell = cells[0].strip()
            m = LINK_RE.match(api_cell)
            if m:
                entry.name = m.group(1)
                entry.url = m.group(2)
            else:
                entry.name = api_cell
                entry.parse_errors.append("API cell does not match [Title](http(s)://...)")
        if len(cells) >= 2:
            entry.description = cells[1].strip()
        if len(cells) >= 3:
            entry.auth = cells[2].strip().strip("`")
        if len(cells) >= 4:
            entry.https = cells[3].strip()
        if len(cells) >= 5:
            entry.cors = cells[4].strip()
        section.entries.append(entry)

    return section


def select_entries(
    section: Section, selected_names: List[str]
) -> List[Entry]:
    """Return entries matching ``selected_names`` in exact order, raising if missing."""
    selected: List[Entry] = []
    for target in selected_names:
        matches = [e for e in section.entries if e.name == target]
        if not matches:
            raise ValueError(
                f"Selected entry {target!r} not found in section {section.title!r}"
            )
        selected.extend(matches)
    return selected
