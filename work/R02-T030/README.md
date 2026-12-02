# Work Evidence — R02-T030 (Repeatable Maintenance Pass: Animals)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#29`
- **Section:** `### Animals` (`README.md#L212` at `HEAD`, `#L181` at pinned `2676ca49`)
- **Observation date:** `2026-12-03`

## Maintenance Pass Summary

- `python3 tools/course_checks/r02-t030.py` generates a deterministic one-command report (`actual/maintenance-report.md` and `actual/maintenance-report.json`) with exact source lines, before/after metadata, separated **Observed Facts** and **Recommendations & Manual Decisions**.
- `Axolotl` (`L215`): HTTP 200 OK, docs confirm `No | Yes | No` -> `KEEP_NO_CHANGE`.
- `Breed Health Score` (`L216`): DNS resolves (`172.67.218.220`, `104.21.45.206`), TLS handshake timed out (`curl exit 28` / `TimeoutError`) -> `HOLD_UNVERIFIED_TIMEOUT` (never removed solely on a single automated failure).
- `Cat Facts` (`L217`, `https://alexwohlbruck.github.io/cat-facts/`): HTTP 200 OK, docs confirm keyless `/facts` over HTTPS -> `KEEP_NO_CHANGE` (selected by `(name, url)` pair so it never collides with `Cat Facts` at `L218`).

## Checks

- `python3 tools/course_checks/r02-t030.py --self-test` -> 5/5 tests passed (exit 0).
- Failing assertion verified to exit non-zero (exit 1).
- No `README.md` edits required.
