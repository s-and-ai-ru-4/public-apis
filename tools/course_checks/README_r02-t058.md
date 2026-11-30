# R02-T058 — Dictionaries Access Requirements Checker

- **Student:** Abhay Soni (`2601010006`)
- **Target Section:** `README.md` → `### Dictionaries`
- **Selected Entries:**
  1. **Chinese Character Web** (`http://ccdb.hemiola.com/`) — Unauthenticated HTTP JSON endpoints (`Auth: No`, `HTTPS: No`).
  2. **Chinese Text Project** (`https://ctext.org/tools/api`) — Public read access without a key; optional `apikey` for higher rate limits (`Auth: No`, `HTTPS: Yes`).
  3. **Collins** (`https://api.collinsdictionary.com/api/v1/documentation/html/`) — Requires registered developer `accessKey` (`Auth: \`apiKey\``, `HTTPS: Yes`).

## Usage
```bash
python3 tools/course_checks/r02-t058.py --self-test
python3 tools/course_checks/r02-t058.py README.md
