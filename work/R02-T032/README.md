# Work Evidence — R02-T032 (Redirect Verification: Food & Drink)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#25`
- **Section:** `### Food & Drink` (`README.md#L1380`)
- **Observation date (UTC):** `2026-12-02` (`2026-12-03` IST)

## Expected vs Actual

| Entry | Line | Original URL | Expected / Offline Fixture Coverage | Actual Live Result | Recommendation |
| --- | --- | --- | --- | --- | --- |
| BaconMockup | 1383 | `https://baconmockup.com/` | `DIRECT_OK` (200) | `DIRECT_OK` (HTTP 200, 1 hop, final `https://baconmockup.com/`) | `KEEP` |
| CalorieNinjas | 1384 | `https://calorieninjas.com/api` | `DIRECT_OK` (200) | `DIRECT_OK` (HTTP 200, 1 hop, final `https://calorieninjas.com/api`) | `KEEP` (note: page displays banner about migrating to API Ninjas, docs still live at `/api`) |
| Chomp | 1385 | `https://chompthis.com/api/` | `DIRECT_OK` (200) | `DIRECT_OK` (HTTP 200, 1 hop, final `https://chompthis.com/api/`) | `KEEP` |

## Offline Fixture Cases (`tools/course_checks/fixtures/r02-t032/cases.json`)

- `direct-200` -> `DIRECT_OK` / `KEEP`
- `permanent-301-to-200` -> `MOVED_RESOURCE` / `PROPOSE_UPDATE_AFTER_REVIEW`
- `temporary-302-to-200` -> `TEMPORARY_REDIRECT` / `KEEP_MONITOR`
- `redirect-loop` -> `REDIRECT_LOOP` / `HOLD_MANUAL_REVIEW`
- `timeout` -> `TRANSIENT_FAILURE` / `HOLD_DO_NOT_REMOVE`
- `transient-503` -> `TRANSIENT_FAILURE` / `HOLD_DO_NOT_REMOVE`
- `login-wall-redirect` -> `LOGIN_WALL` / `HOLD_MANUAL_REVIEW`

## Checks

- `python3 tools/course_checks/r02-t032.py --self-test` -> 4/4 tests passed (exit 0), output in `actual/self-test.txt`.
- Non-zero failure check verified by asserting a deliberately mismatched expectation exits with code 1.
- No `README.md` edits required.
