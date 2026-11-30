# R02-T039 access audit checker

Run from the repository root:

```sh
python3 tools/course_checks/r02-t039.py
python3 tools/course_checks/r02-t039.py --self-test
```

The checker reads only the `Books` section of `README.md`, verifies that all three assigned entries are present, and prints their source line numbers with the assigned access-audit status. Each audit record must state authentication, registration, payment, environment, verification status, a source URL, and a note. Unavailable provider documentation is marked `unverified`; the checker does not infer that it is free or broken. Offline fixtures cover a complete audit and a missing-evidence failure.

The manually researched audit is in `work/R02-T039/inputs/access-audit.json`; exact evidence and decisions are in `work/R02-T039/expected/access-evidence.md`.
