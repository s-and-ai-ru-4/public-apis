# Work Evidence — R02-T033 (Duplicate Detection: Environment)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#26`
- **Section:** `### Environment` (`README.md#L1198` at `HEAD`, `#L1055` at pinned `2676ca49`)

## Selected Entries Verification

| Entry | Line (`HEAD`) | URL | Normalized URL | Duplicate Matches in `### Environment` |
| --- | --- | --- | --- | --- |
| AirNow | 1201 | `https://docs.airnowapi.org/` | `https://docs.airnowapi.org/` | None (`UNIQUE`) |
| BreezoMeter Pollen | 1202 | `https://docs.breezometer.com/api-documentation/pollen-api/v2/` | `https://docs.breezometer.com/api-documentation/pollen-api/v2` | None (`UNIQUE`) |
| Calendrier Tempo | 1203 | `https://www.calendrier-tempo.fr/api-tempo` | `https://www.calendrier-tempo.fr/api-tempo` | None (`UNIQUE`) |

Across all 36 entries in `### Environment`, there are 0 exact duplicates and 0 normalized duplicates.

## Offline Fixtures & Normalization Guarantees

- Exact duplicate detection (`https://docs.airnowapi.org/` at lines 4 & 6).
- Conservative normalization (lowercase scheme/host + default `:443` port + trailing slash at line 5).
- Query parameters (`?dataset=air` vs `?dataset=water`) and meaningful fragments (`#air-quality` vs `#pollen-index`) remain distinct and are never merged.
- Deletions are proposed only when `manual_reviews.json` supplies a manually reviewed pair.

## Checks

- `python3 tools/course_checks/r02-t033.py --self-test` -> 4/4 tests passed (exit 0).
- Failing assertion verified to exit non-zero (exit 1).
- No `README.md` edits required.
