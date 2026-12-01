# R02-T027 — Classify failures correctly: Machine Learning (Task 5 of 5)

**Student:** Turanya (`2601010370`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Machine Learning` at L1744) and current `HEAD` (L1945)
**Check:** `python3 tools/course_checks/r02-t027.py --self-test` — **30/30 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Selected entries & live probe ([live-probe.json](live-probe.json))

| Line (pinned) | Line (HEAD) | API | URL | Label | Status | Recommendation |
|---|---|---|---|---|---|---|
| 1747 | 1948 | AI Economics Tools | `https://piszczek.pl/tools/api` | `OK` | 200 (HEAD) | `KEEP` |
| 1748 | 1949 | AI For Thai | `https://aiforthai.in.th/index.php` | `OK` | 200 (HEAD) | `KEEP` |
| 1749 | 1951 | AI Stupid Level | `https://aistupidlevel.info/api-docs` | `OK` | 200 (HEAD) | `KEEP` |

All three selected entries return HTTP 200 and are kept; no `README.md` edits are needed.

## Classification labels & fallback policy

- `2xx` -> `OK`
- `404` / `410` -> `NOT_FOUND` (still `KEEP` unless manually confirmed missing in `manual.json`)
- `429` -> `RATE_LIMITED` (`KEEP`)
- `403` -> `FORBIDDEN` (`KEEP`)
- `5xx` -> `SERVER_ERROR` (`KEEP`)
- `socket.timeout` / `TimeoutError` -> `TIMEOUT` (`KEEP`)
- `socket.gaierror` -> `DNS_FAILURE` (`KEEP`)
- `ConnectionError` / `ssl.SSLError` -> `CONNECTION_ERROR` (`KEEP`)
- `HEAD` is attempted first; HTTP `405` or `501` triggers automatic fallback to `GET` with `get_fallback: true` recorded.

## Fixture verification

`tools/course_checks/fixtures/r02-t027/cases.json` and `manual.json` plus a local `127.0.0.1` loopback HTTP server verify:
- Distinct labels for `200` (`OK`), `404` (`NOT_FOUND`), `429` (`RATE_LIMITED`), `403` (`FORBIDDEN`), `503` (`SERVER_ERROR`), `TIMEOUT`, `DNS_FAILURE`, and `CONNECTION_ERROR`.
- `HEAD 405 -> GET 200` and `HEAD 501 -> GET 200` fallback recording both attempts.
- Automated failure labels never recommend removal; `REMOVE` requires `confirmed_missing: true` and non-empty `evidence`.
