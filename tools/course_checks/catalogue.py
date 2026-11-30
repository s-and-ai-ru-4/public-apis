"""Shared, standard-library-only helpers for the R02 course checks.

The public-apis README is a sequence of ``### Category`` sections, each
holding a Markdown table of the form::

    API | Description | Auth | HTTPS | CORS |
    |:---|:---|:---|:---|:---|
    | [Name](https://link) | Description | `apiKey` | Yes | Unknown |

This module parses that structure into plain data so that every check in
``tools/course_checks`` works on the same, well-tested representation.
Nothing here touches the network.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_README = REPO_ROOT / "README.md"

# Commit the course issues pin their line numbers to.
PINNED_COMMIT = "2676ca49d557ef14a0f478311506dae947639028"

# Accepted values, from CONTRIBUTING.md at the pinned commit.
AUTH_VALUES = ("apiKey", "OAuth", "X-Mashape-Key", "User-Agent", "No")
HTTPS_VALUES = ("Yes", "No")
CORS_VALUES = ("Yes", "No", "Unknown")
MAX_DESCRIPTION = 100
HEADER_CELLS = ("API", "Description", "Auth", "HTTPS", "CORS")
FIELDS = ("name", "url", "description", "auth", "https", "cors")


@dataclass
class Entry:
    """One table row of a category."""

    line: int                      # 1-based line number in the source file
    raw: str                       # the row exactly as written
    name: str = ""
    url: str = ""
    description: str = ""
    auth: str = ""                 # backticks stripped, e.g. "apiKey"
    https: str = ""
    cors: str = ""
    cells: List[str] = field(default_factory=list)  # unstripped cells
    errors: List[str] = field(default_factory=list)  # parse problems

    @property
    def ok(self) -> bool:
        return not self.errors

    def as_dict(self) -> Dict[str, object]:
        return {
            "line": self.line, "name": self.name, "url": self.url,
            "description": self.description, "auth": self.auth,
            "https": self.https, "cors": self.cors, "errors": list(self.errors),
        }


@dataclass
class Section:
    """A ``### Heading`` block and everything until the next heading."""

    title: str
    line: int                      # 1-based line of the heading
    level: int                     # number of leading '#'
    lines: List[Tuple[int, str]] = field(default_factory=list)  # body lines
    entries: List[Entry] = field(default_factory=list)


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

def read_text(readme: Optional[str] = None, rev: Optional[str] = None) -> str:
    """Return README text from a path, or from ``git show <rev>:README.md``."""
    if rev:
        out = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "show", f"{rev}:README.md"],
            check=True, capture_output=True,
        )
        return out.stdout.decode("utf-8")
    path = Path(readme) if readme else DEFAULT_README
    return path.read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# Row parsing
# --------------------------------------------------------------------------

def split_cells(row: str) -> Optional[List[str]]:
    """Split ``| a | b |`` into ``[' a ', ' b ']``; ``None`` if not a row.

    A ``|`` inside a Markdown link target or inside backticks does not
    split a cell.
    """
    if not row.startswith("|"):
        return None
    cells, buf = [], []
    depth_sq = depth_par = 0       # depth_par only counts inside "](...)"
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
        # text after the last pipe: the row is missing its closing '|'
        cells.append(tail)
        cells.append(None)  # type: ignore[arg-type]  # marker
    return cells


def parse_link(cell: str) -> Optional[Tuple[str, str]]:
    """Parse ``[Name](url)`` allowing balanced parentheses inside ``url``.

    Returns ``(name, url)`` or ``None`` when the cell is not exactly one
    Markdown link.
    """
    cell = cell.strip()
    if not cell.startswith("["):
        return None
    depth, i = 0, 0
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
    rest = cell[i + 1:]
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
                if rest[j + 1:].strip():
                    return None          # trailing text after the link
                if not re.match(r"^https?://\S+$", url):
                    return None
                return name, url
    return None


def parse_entry(line: int, row: str) -> Entry:
    """Parse one table row; problems are collected in ``Entry.errors``."""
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
            entry.errors.append(f"column {idx + 1} ({HEADER_CELLS[idx] if idx < 5 else '?'}) is empty")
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
    """CONTRIBUTING.md: each column is padded with exactly one space."""
    errs = []
    for idx, cell in enumerate(entry.cells):
        if cell is None or not cell.strip():
            continue
        lead = len(cell) - len(cell.lstrip(" "))
        trail = len(cell) - len(cell.rstrip(" "))
        if lead != 1 or trail != 1:
            errs.append(f"column {idx + 1} must be padded with exactly one space on each side")
    return errs


def url_problems(entry: Entry) -> List[str]:
    """Characters that break the rendered table or the link."""
    errs = []
    if "|" in entry.url:
        errs.append("unescaped '|' in URL splits the table cell; encode it as %7C")
    return errs


def validate_values(entry: Entry) -> List[str]:
    """Value-level rules from CONTRIBUTING.md (on top of parse errors)."""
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


# --------------------------------------------------------------------------
# Section parsing
# --------------------------------------------------------------------------

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")


def parse_sections(text: str) -> List[Section]:
    """Split the document into heading sections (any level)."""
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
        if line.startswith("| ") or line.startswith("|["):
            if not re.match(r"^\|\s*:?-{3,}", line):
                current.entries.append(parse_entry(no, line))
        elif line.startswith("|") and not re.match(r"^\|\s*:?-{3,}", line):
            current.entries.append(parse_entry(no, line))
    return sections


def find_section(text: str, title: str, level: int = 3) -> Section:
    matches = [s for s in parse_sections(text) if s.title == title and s.level == level]
    if not matches:
        raise KeyError(f"section '{'#' * level} {title}' not found")
    return matches[0]


def sort_key(name: str) -> str:
    """Ordering key used by scripts/validate/format.py (case-insensitive)."""
    return name.upper()


def markdown_table(headers: List[str], rows: List[List[str]]) -> str:
    def esc(v: object) -> str:
        return str(v).replace("|", "\\|").replace("\n", " ")
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(out)
