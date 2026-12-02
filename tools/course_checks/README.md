# Course Check: R02-T032 (Redirect Verification — Food & Drink)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#25`
- **Section:** `### Food & Drink` in `README.md`
- **Selected entries:**
  - `BaconMockup`: `https://baconmockup.com/`
  - `CalorieNinjas`: `https://calorieninjas.com/api`
  - `Chomp`: `https://chompthis.com/api/`

## Usage

```bash
# Offline self-test (scripted redirect fixtures + 127.0.0.1 loopback server)
python3 tools/course_checks/r02-t032.py --self-test

# Inspect README.md lines offline (or against the pinned commit)
python3 tools/course_checks/r02-t032.py --rev 2676ca49d557ef14a0f478311506dae947639028

# Bounded live redirect check on the 3 selected entries only (10s timeout, sequential)
python3 tools/course_checks/r02-t032.py --live --json
```

Uses Python 3 standard library only; no API key required.
