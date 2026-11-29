# R02-T054 — Classify failures correctly: Art & Design (Task 3 of 5)

**Student:** Akshat Kumar (`2601010018`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Art & Design` at L265) and current `HEAD` (L298)
**Check:** `python3 tools/course_checks/r02-t054.py --self-test` — **25/25 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Live probe results for selected entries ([live-probe.json](live-probe.json))

| Line (pinned) | Line (HEAD) | API | URL | Label | Recommendation |
|---|---|---|---|---|---|
| 268 | 301 | 3DTexel | `https://3dtexel.com/developers/#public-api` | `OK` (200) | `KEEP` |
| 269 | 302 | Améthyste | `https://api.amethyste.moe/` | `TIMEOUT` (TLS handshake timed out) | `KEEP - timed out; retry later` |
| 270 | 303 | Art Institute of Chicago | `https://api.artic.edu/docs/` | `FORBIDDEN` (403 Cloudflare challenge) | `KEEP - access refused (403, often bot protection); verify in browser` |

No link is removed because of a single automated failure. Only a manually confirmed missing resource (`confirmed_missing: true` with evidence in `manual.json`) is recommended for removal.

## Offline fixture & loopback verification

`tools/course_checks/fixtures/r02-t054/responses.json` and the local `127.0.0.1` loopback HTTP server verify:
- Distinct classification labels for `200` (`OK`), `404`/`410` (`NOT_FOUND`), `429` (`RATE_LIMITED`), `403` (`FORBIDDEN`), `503` (`SERVER_ERROR`), `TIMEOUT`, `DNS_FAILURE`, and `CONNECTION_ERROR`.
- `HEAD 405 -> GET 200` fallback (`get_fallback: true`) recording both attempts.
- Removal policy: all automated failures recommend `KEEP`; `REMOVE` requires `confirmed_missing: true` and an evidence string.
