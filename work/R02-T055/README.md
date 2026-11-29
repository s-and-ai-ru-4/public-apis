# R02-T055 — Verify entry metadata: Sports & Fitness (Task 4 of 5)

**Student:** Akshat Kumar (`2601010018`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Sports & Fitness` at L2352) and current `HEAD` (L2607)
**Check:** `python3 tools/course_checks/r02-t055.py --self-test` — **12/12 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Evidence table for selected entries ([check-output.md](check-output.md))

| Line (pinned) | Line (HEAD) | API | Field | Catalogue | Observed (official docs / endpoint) | Proposed | Source URL |
|---|---|---|---|---|---|---|---|
| 2355 | 2610 | 5DollarFootball | Auth | `apiKey` | `Authorization: Bearer fb_live_your_key` | `apiKey` (no change) | `https://5dollarfootballapi.com/` |
| 2355 | 2610 | 5DollarFootball | HTTPS | `Yes` | Docs & `https://api.5dollarfootballapi.com/v1/` over HTTPS | `Yes` (no change) | `https://5dollarfootballapi.com/` |
| 2355 | 2610 | 5DollarFootball | CORS | `Yes` | `access-control-allow-origin: *` | `Yes` (no change) | `https://api.5dollarfootballapi.com/v1/fixtures?status=live` |
| 2356 | 2611 | AcesAPI | Auth | `apiKey` | `x-api-key` / Bearer key documented | `apiKey` (no change) | `https://acesapi.com/docs` |
| 2356 | 2611 | AcesAPI | HTTPS | `Yes` | Docs & `https://mcp.acesapi.com/v1/` over HTTPS | `Yes` (no change) | `https://acesapi.com/docs` |
| 2356 | 2611 | AcesAPI | CORS | `Yes` | `access-control-allow-origin: *` | `Yes` (no change) | `https://acesapi.com/docs` |
| 2357 | 2612 | API-FOOTBALL | Auth | `apiKey` | `x-apisports-key` header required | `apiKey` (no change) | `https://www.api-football.com/documentation-v3` |
| 2357 | 2612 | API-FOOTBALL | HTTPS | `Yes` | `https://v3.football.api-sports.io/status` over HTTPS | `Yes` (no change) | `https://www.api-football.com/documentation-v3` |
| 2357 | 2612 | API-FOOTBALL | CORS | `Yes` | `OPTIONS` preflight returns `204` with `access-control-allow-origin: *` | `Yes` (no change) | `https://v3.football.api-sports.io/status` |

All three selected entries match their official documentation; no `README.md` edits are needed.
