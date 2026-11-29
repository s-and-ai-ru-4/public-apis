# R02-T052 — Detect probable duplicates: Anti-Malware (Task 1 of 5)

**Student:** Akshat Kumar (`2601010018`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Anti-Malware` at L241) and current `HEAD` (L273)
**Check:** `python3 tools/course_checks/r02-t052.py --self-test` — **7/7 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Selected entries

| Line (pinned) | Line (HEAD) | API | URL | Status |
|---|---|---|---|---|
| 244 | 276 | AbuseIPDB | `https://docs.abuseipdb.com/` | `UNIQUE` |
| 245 | 277 | AlienVault Open Threat Exchange (OTX) | `https://otx.alienvault.com/api` | `UNIQUE` |
| 246 | 279 | CAPEsandbox | `https://capev2.readthedocs.io/en/latest/usage/api.html` | `UNIQUE` |

All entries in the `Anti-Malware` section are distinct; no duplicates exist and no `README.md` edits are required.

## Fixture verification

`tools/course_checks/fixtures/r02-t052/duplicates.md` and `reviews.json` verify:
- Exact duplicate URLs (`https://example.org/scanner`) are grouped with line numbers (`L14`, `L15`).
- Conservative URL normalization (scheme/host case, default port `:443`, trailing slash) groups `https://Docs.Example.ORG:443/api/` and `https://docs.example.org/api`.
- Query parameters (`?mode=hash` vs `?mode=url`) and meaningful fragments (`#v1-auth` vs `#v2-scan`) are kept distinct and never automatically merged.
- Deletion proposals require a manually reviewed pair (`confirmed_duplicate: true` with `rationale` and `source_url`); unreviewed pairs remain `REVIEW_PAIR`.
- No link is removed solely because an automated request failed.
