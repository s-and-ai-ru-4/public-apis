# R02-T040 Patent maintenance report

Run from the repository root:

```sh
python3 tools/course_checks/r02-t040.py
python3 tools/course_checks/r02-t040.py --self-test
```

The report reads only the `Patent` section of `README.md`, retains the exact source line for EPO, PatentsView, and TIPO, and compares each current row with its proposed metadata. It separates observed facts from manual decisions and lists the supporting sources. The offline fixtures check stable report output and a failure when an assigned entry is missing.

The decision input and full evidence are saved under `work/R02-T040/inputs/` and `work/R02-T040/expected/`.
