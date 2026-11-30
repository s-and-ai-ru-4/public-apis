# R02-T037 — Classify failures correctly: Games & Comics (task 4 of 5)

**Student:** Hemant Kumar (2601010153) · **Source:** `README.md` at the pinned commit `2676ca49`, line 1260
**Check:** `python3 tools/course_checks/r02-t037.py --self-test`, which passes 26/26 and exits 0 ([self-test.log](self-test.log)). Under `unshare -rn` it passes 17/17; the loopback block is skipped because there is no `lo` interface ([self-test-no-network.log](self-test-no-network.log)).

## Labels produced by the fixtures

| Fixture | Label |
|---|---|
| 200 | `OK` |
| 404 / 410 | `NOT_FOUND` |
| 429 | `RATE_LIMITED` |
| HEAD 405, then GET 200 | `OK` (`get_fallback: true`) |
| timeout | `TIMEOUT` |
| DNS failure (`socket.gaierror`) | `DNS_FAILURE` |
| 403 | `FORBIDDEN` |
| 5xx | `SERVER_ERROR` |
| connection refused | `CONNECTION_ERROR` |

Each label is tested twice:

* with a scripted transport that raises exactly what `urllib` raises;
* through real `urllib` against a local `127.0.0.1` HTTP server, where `/slow` sleeps past the timeout and `/nohead` answers HEAD with 405.

## Removal policy, tested

* Every automated label, including `NOT_FOUND`, gives **KEEP**.
* `REMOVE` appears only when `manual.json` has `confirmed_missing: true` **and** an evidence string.

## Live run of the selected entries ([live-probe-sandbox.json](live-probe-sandbox.json))

| API | Result from the course sandbox | Recommendation |
|---|---|---|
| AmiiboAPI (`https://amiiboapi.com/`) | `CONNECTION_ERROR`: the sandbox's egress proxy refused the host | KEEP |
| Animal Crossing: New Horizons (`http://acnhapi.com/`) | `DNS_FAILURE` | KEEP, needs manual confirmation |
| Astroworld (`https://api.astroworldmc.com`) | `CONNECTION_ERROR`: the sandbox's egress proxy refused the host | KEEP |

None of these is evidence about the APIs themselves. They come from the sandbox's network policy, which is exactly why one failed request must not remove a link.

The proxy's "403 Forbidden" is a tunnel error. It is correctly labelled `CONNECTION_ERROR`, not the site's own `FORBIDDEN`.

**Animal Crossing: New Horizons** is the one candidate worth following up ([manual.json](manual.json)):

* Its source repository was archived on 2023-04-20.
* A third-party monitor marked the API as dead on 2026-04-01.

Neither is a shutdown notice, so it stays at `confirmed_missing: false`. Recommend removal only after checking the endpoints by hand.
