# Course Check: R02-T033 (Duplicate Detection — Environment)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#26`
- **Section:** `### Environment` in `README.md`
- **Selected entries:**
  - `AirNow`: `https://docs.airnowapi.org/`
  - `BreezoMeter Pollen`: `https://docs.breezometer.com/api-documentation/pollen-api/v2/`
  - `Calendrier Tempo`: `https://www.calendrier-tempo.fr/api-tempo`

## Usage

```bash
# Offline self-test (exact, normalized, query-distinct, fragment-distinct, manual review gate)
python3 tools/course_checks/r02-t033.py --self-test

# Inspect README.md ### Environment (or against the pinned commit)
python3 tools/course_checks/r02-t033.py --rev 2676ca49d557ef14a0f478311506dae947639028
python3 tools/course_checks/r02-t033.py --json
```

Uses Python 3 standard library only; no API key required.
