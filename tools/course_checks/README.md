# Course Check: R02-T030 (Repeatable Maintenance Pass — Animals)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#29`
- **Section:** `### Animals` in `README.md`
- **Selected entries:**
  - `Axolotl`: `https://theaxolotlapi.netlify.app/`
  - `Breed Health Score`: `https://breedhealthscore.com/developers/`
  - `Cat Facts`: `https://alexwohlbruck.github.io/cat-facts/`

## Usage

```bash
# Offline self-test (deterministic repeatability, fact/recommendation separation, timeout hold)
python3 tools/course_checks/r02-t030.py --self-test

# One-command scoped maintenance pass on README.md (or pinned commit)
python3 tools/course_checks/r02-t030.py
python3 tools/course_checks/r02-t030.py --rev 2676ca49d557ef14a0f478311506dae947639028
python3 tools/course_checks/r02-t030.py --json
```

Uses Python 3 standard library only; no API key required.
