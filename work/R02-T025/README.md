# R02-T025 — Verify entry metadata: Social (Task 3 of 5)

**Student:** Turanya (`2601010370`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Social` at L2286) and current `HEAD` (L2536)
**Check:** `python3 tools/course_checks/r02-t025.py --self-test` — **12/12 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Selected entries

| Line (pinned) | Line (HEAD) | API | URL | Auth | HTTPS | CORS | Status |
|---|---|---|---|---|---|---|---|
| 2289 | 2539 | 4chan | `https://github.com/4chan/4chan-API` | `No` | `Yes` | `Yes` | OK |
| 2290 | 2540 | API Direct | `https://apidirect.io/docs` | `apiKey` | `Yes` | `Yes` | OK |
| 2291 | 2541 | Ayrshare | `https://www.ayrshare.com` | `apiKey` | `Yes` | `Yes` | OK |

All three selected entries have all required fields present with valid values per CONTRIBUTING.md, and all fields match their official documentation. No catalogue edits are required.

## Live request verification

Each selected entry was verified with a low-concurrency HTTP request with a 10-second timeout:
- `4chan`: HTTP 200 (`https://github.com/4chan/4chan-API`).
- `API Direct`: HTTP 200 (`https://apidirect.io/docs`).
- `Ayrshare`: HTTP 200 (`https://www.ayrshare.com`).

No link is removed solely because a single automated request failed.

## Fixture verification

`tools/course_checks/fixtures/r02-t025/social.md` and `evidence.json` verify:
- Complete entry passes required-field checks.
- Entries with missing columns, empty Auth cells, or invalid HTTPS values fail the check.
- Real changes record source URL, observed value, and proposed value.
- Matching values produce no catalogue change.
- Conflicting evidence produces no change.
- A failed request is not treated as evidence.
- Evidence missing a source URL or with invalid proposed values is rejected.
