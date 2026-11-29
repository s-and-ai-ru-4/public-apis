# R02-T050 — Verify redirects: Anti-Malware (Task 5 of 5)

**Student:** Akshat Kumar (`2601010018`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Anti-Malware` at L241) and current `HEAD` (L273)
**Check:** `python3 tools/course_checks/r02-t050.py --self-test` — **16/16 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Live redirect check for selected entries ([live-redirects.json](live-redirects.json))

| Line (pinned) | Line (HEAD) | API | URL | Final URL | Label | Observed Date (UTC) |
|---|---|---|---|---|---|---|
| 244 | 276 | AbuseIPDB | `https://docs.abuseipdb.com/` | `https://docs.abuseipdb.com/` | `DIRECT_OK` (HEAD 200) | `2026-11-29` |
| 245 | 277 | AlienVault Open Threat Exchange (OTX) | `https://otx.alienvault.com/api` | `https://otx.alienvault.com/api` | `DIRECT_OK` (HEAD 404 -> GET 200) | `2026-11-29` |
| 246 | 279 | CAPEsandbox | `https://capev2.readthedocs.io/en/latest/usage/api.html` | `https://capev2.readthedocs.io/en/latest/usage/api.html` | `DIRECT_OK` (HEAD 200) | `2026-11-29` |

All three selected entries resolve directly (`200 OK`) with 0 redirects; no `README.md` edits are needed.

## Fixture & loopback verification

`tools/course_checks/fixtures/r02-t050/redirects.json` and the local `127.0.0.1` loopback HTTP server verify:
- `200` -> `DIRECT_OK`
- `301 -> 200` -> `MOVED_PERMANENTLY` (records final official URL and observation date)
- `302 -> 200` -> `MOVED_TEMPORARILY`
- Redirect loop / hop budget exceeded -> `REDIRECT_LOOP`
- Redirect to `/login` -> `LOGIN_WALL`
- Timeout -> `TRANSIENT_FAILURE`
- `HEAD 404 -> GET 200` fallback -> `DIRECT_OK`
- No link is removed on any automated failure.
