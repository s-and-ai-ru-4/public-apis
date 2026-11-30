# R02-T057: Machine Learning Section Formatting & Ordering Checker

Validates the Machine Learning table in README.md against CONTRIBUTING.md formatting and alphabetical ordering rules while preserving source line numbers.

## Assigned Entries
- AI Economics Tools: https://piszczek.pl/tools/api
- AI For Thai: https://aiforthai.in.th/index.php
- AI Stupid Level: https://aistupidlevel.info/api-docs

## Usage
Run offline self-tests:
    python3 tools/course_checks/r02-t057.py --self-test

Validate README.md:
    python3 tools/course_checks/r02-t057.py README.md
