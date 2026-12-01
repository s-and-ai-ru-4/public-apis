# R02-T043 category placement checker

Run from the repository root:

```sh
python3 tools/course_checks/r02-t043.py
python3 tools/course_checks/r02-t043.py --self-test
```

The checker reads `README.md`, records the source line and category for Advice Slip, Astro Agents, and AstroWay, and checks for repeated `Personality` or `Science & Math` headings. Its decisions use the linked providers' stated API subjects, not name keywords. Offline fixtures cover a correct placement and a deliberately misplaced entry with a repeated heading.

The manual decisions and source links are in `work/R02-T043/inputs/category-decisions.json`; expected and actual reports are saved under `work/R02-T043/`.
