"""Shared, standard-library-only parser and helpers for R02 course checks.

Parses ``README.md`` (either from disk or from a pinned git commit) into
``Section`` and ``Entry`` objects while preserving 1-based source line numbers.
"""

from __future__ import annotations

import re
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
HEADER_CELLS = ("API", "Description", "Auth", "HTTPS", "CORS")
FIELDS = ("name", "url", "description", "auth", "https", "cors")


@dataclass
class Entry:
    """One Markdown table row in a category section."""

    line: int
    raw: str
    name: str = ""
    url: str = ""
    description: str = ""
    auth: str = ""
    https: str = ""
    cors: str = ""
    cells: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def as_dict(self) -> Dict[str, object]:
        return {
            "line": self.line,
            "name": self.name,
            "url": self.url,
            "description": self.description,
            "auth": self.auth,
            "https": self.https,
            "cors": self.cors,
            "errors": list(self.errors),
        }


@dataclass
class Section:
    """A ``### Heading`` block and its entries."""

    title: str
    line: int
    level: int
    lines: List[Tuple[int, str]] = field(default_factory=list)
    entries: List[Entry] = field(default_factory=list)


def read_text(readme: Optional[str] = None, rev: Optional[str] = None) -> str:
    """Return README text from a file path or from ``git show <rev>:README.md``."""
    if rev:
        out = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "show", f"{rev}:README.md"],
            check=True,
            capture_output=True,
        )
        return out.stdout.decode("utf-8")
    path = Path(readme) if readme else DEFAULT_README
    return path.read_text(encoding="utf-8")


def split_cells(row: str) -> Optional[List[str]]:
    """Split ``| a | b |`` into ``[' a ', ' b ']``; ``None`` if not a table row."""
    if not row.startswith("|"):
        return None
    cells: List[str] = []
    buf: List[str] = []
    depth_sq = 0
    depth_par = 0
    in_code = False
    prev = ""
    for ch in row[1:]:
        if ch == "`" and not depth_par:
            in_code = not in_code
        elif not in_code:
            if depth_par:
                if ch == "(":
                    depth_par += 1
                elif ch == ")":
                    depth_par -= 1
            elif ch == "(" and prev == "]":
                depth_par = 1
            elif ch == "[":
                depth_sq += 1
            elif ch == "]" and depth_sq:
                depth_sq -= 1
        prev = ch
        if ch == "|" and not in_code and depth_sq == 0 and depth_par == 0:
            cells.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf)
    if tail.strip():
        cells.append(tail)
        cells.append(None)  # type: ignore[arg-type]
    return cells


def parse_link(cell: str) -> Optional[Tuple[str, str]]:
    """Parse ``[Name](url)`` allowing balanced parentheses inside ``url``."""
    cell = cell.strip()
    if not cell.startswith("["):
        return None
    depth = 0
    i = 0
    for i, ch in enumerate(cell):
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                break
    else:
        return None
    name = cell[1:i]
    rest = cell[i + 1 :]
    if not rest.startswith("(") or not name.strip():
        return None
    depth = 0
    for j, ch in enumerate(rest):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                url = rest[1:j]
                if rest[j + 1 :].strip():
                    return None
                if not re.match(r"^https?://\S+$", url):
                    return None
                return name, url
    return None


def parse_entry(line: int, row: str) -> Entry:
    """Parse one table row, collecting any structural issues in ``Entry.errors``."""
    entry = Entry(line=line, raw=row)
    cells = split_cells(row)
    if cells is None:
        entry.errors.append("not a table row (must start with '|')")
        return entry
    if cells and cells[-1] is None:
        entry.errors.append("row does not end with '|'")
        cells = cells[:-1]
    entry.cells = cells
    if len(cells) != 5:
        entry.errors.append(f"expected 5 columns, found {len(cells)}")
    for idx, cell in enumerate(cells):
        if not cell.strip():
            col_name = HEADER_CELLS[idx] if idx < 5 else "?"
            entry.errors.append(f"column {idx + 1} ({col_name}) is empty")
    stripped = [c.strip() for c in cells] + [""] * 5
    link = parse_link(stripped[0]) if stripped[0] else None
    if stripped[0] and link is None:
        entry.errors.append('title must be a single Markdown link "[Name](http...)"')
    if link:
        entry.name, entry.url = link
    entry.description = stripped[1]
    entry.auth = stripped[2].strip("`")
    entry.https = stripped[3]
    entry.cors = stripped[4]
    return entry


def padding_problems(entry: Entry) -> List[str]:
    """Validate single-space cell padding per CONTRIBUTING.md."""
    errs: List[str] = []
    for idx, cell in enumerate(entry.cells):
        if cell is None or not cell.strip():
            continue
        lead = len(cell) - len(cell.lstrip(" "))
        trail = len(cell) - len(cell.rstrip(" "))
        if lead != 1 or trail != 1:
            errs.append(f"column {idx + 1} must be padded with exactly one space on each side")
    return errs


def url_problems(entry: Entry) -> List[str]:
    """Check for characters that break the rendered Markdown table or link."""
    errs: List[str] = []
    if "|" in entry.url:
        errs.append("unescaped '|' in URL splits the table cell; encode it as %7C")
    return errs


def validate_values(entry: Entry) -> List[str]:
    """Validate Auth, HTTPS, CORS, and Description length against CONTRIBUTING.md."""
    errs: List[str] = []
    raw_auth = entry.cells[2].strip() if len(entry.cells) > 2 else ""
    if entry.auth:
        if entry.auth not in AUTH_VALUES:
            errs.append(f"Auth '{entry.auth}' is not one of {', '.join(AUTH_VALUES)}")
        elif entry.auth != "No" and raw_auth != f"`{entry.auth}`":
            errs.append(f"Auth '{entry.auth}' must be wrapped in backticks")
    if entry.https and entry.https not in HTTPS_VALUES:
        errs.append(f"HTTPS '{entry.https}' is not one of {', '.join(HTTPS_VALUES)}")
    if entry.cors and entry.cors not in CORS_VALUES:
        errs.append(f"CORS '{entry.cors}' is not one of {', '.join(CORS_VALUES)}")
    if entry.description and len(entry.description) > MAX_DESCRIPTION:
        errs.append(f"description is {len(entry.description)} characters (max {MAX_DESCRIPTION})")
    return errs


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")


def parse_sections(text: str) -> List[Section]:
    """Split Markdown document into heading sections."""
    sections: List[Section] = []
    current: Optional[Section] = None
    in_fence = False
    for no, line in enumerate(text.split("\n"), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        m = None if in_fence else HEADING_RE.match(line)
        if m:
            current = Section(title=m.group(2), line=no, level=len(m.group(1)))
            sections.append(current)
            continue
        if current is None:
            continue
        current.lines.append((no, line))
        if line.startswith("|") and not re.match(r"^\|\s*:?-{3,}", line):
            current.entries.append(parse_entry(no, line))
    return sections


def find_section(text: str, title: str, level: int = 3) -> Section:
    """Find the first section matching ``title`` and heading ``level``."""
    matches = [s for s in parse_sections(text) if s.title == title and s.level == level]
    if not matches:
        raise KeyError(f"section '{'#' * level} {title}' not found")
    return matches[0]


def sort_key(name: str) -> str:
    """Case-insensitive ordering key matching ``scripts/validate/format.py``."""
    return name.upper()


def markdown_table(headers: List[str], rows: List[List[object]]) -> str:
    """Render a GFM Markdown table."""
    def esc(v: object) -> str:
        return str(v).replace("|", "\\|").replace("\n", " ")

    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(out)
