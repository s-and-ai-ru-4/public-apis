# R02-T023 — Detect probable duplicates: Personality (Task 1 of 5)

**Student:** Turanya (`2601010370`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Personality` at L2002) and current `HEAD` (L2228)
**Check:** `python3 tools/course_checks/r02-t023.py --self-test` — **7/7 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Selected entries

| Line (pinned) | Line (HEAD) | API | URL | Status |
|---|---|---|---|---|
| 2005 | 2231 | Advice Slip | `http://api.adviceslip.com/` | `UNIQUE` |
| 2006 | 2232 | Astro Agents | `https://astro-agent.dev/llms.txt` | `UNIQUE` |
| 2007 | 2233 | AstroWay | `https://api.astroway.info/docs/` | `UNIQUE` |

All entries in the `Personality` section are distinct; no duplicates exist and no `README.md` edits are required.

## Live request verification

Each selected entry was verified with a low-concurrency HTTP request with a 10-second timeout:
- `Advice Slip` (`http://api.adviceslip.com/`): HTTP 200 (redirects cleanly to `https://api.adviceslip.com/`).
- `Astro Agents` (`https://astro-agent.dev/llms.txt`): HTTP 200.
- `AstroWay` (`https://api.astroway.info/docs/`): HTTP 200.

No link is removed solely because a single automated request failed.

## Fixture verification

`tools/course_checks/fixtures/r02-t023/duplicates.md` and `reviews.json` verify:
- Exact duplicate URLs (`https://example.org/quotes`) are grouped with line numbers (`L14`, `L15`).
- Conservative URL normalization (scheme/host case, default port `:443`, trailing slash) groups `https://Docs.Example.ORG:443/api/` and `https://docs.example.org/api`.
- Query parameters (`?type=life` vs `?type=work`) and meaningful fragments (`#v1-auth` vs `#v2-scan`) are kept distinct and never automatically merged.
- Deletion proposals require a manually reviewed pair (`confirmed_duplicate: true` with `rationale` and `source_url`); unreviewed pairs remain `REVIEW_PAIR`.
- No link is removed solely because an automated request failed.
