# Course Check: R02-T028 (Ordering & Formatting — News)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#27`
- **Section:** `### News` in `README.md`
- **Selected entries:**
  - `Mediastack`: `https://mediastack.com?utm_source=Github&utm_medium=Referral&utm_campaign=Public-apis-repo-Best-sellers`
  - `Associated Press`: `https://developer.ap.org/`
  - `Chronicling America`: `http://chroniclingamerica.loc.gov/about/api/`

## Usage

```bash
# Offline self-test (valid UTF-8/non-English, malformed lines, unordered fixture)
python3 tools/course_checks/r02-t028.py --self-test

# Inspect README.md ### News (or against the pinned commit)
python3 tools/course_checks/r02-t028.py --rev 2676ca49d557ef14a0f478311506dae947639028
python3 tools/course_checks/r02-t028.py --json
```

Uses Python 3 standard library only; no API key required.
