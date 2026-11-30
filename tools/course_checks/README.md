# Task 1 duplicate checker

Run these commands from the repository folder:

    python3 tools/course_checks/r02-t042.py
    python3 tools/course_checks/r02-t042.py --self-test

The checker looks for these entries in README.md:

- 10ML Fragrance Index — line 2096
- 221 — line 2097
- 49 Gallery Historical Data — line 2098

It compares URLs while preserving paths, query parameters, and fragments.
The current result is that no possible duplicates were found.
