# Task 2 metadata checker

Run from the repository root:

```sh
python3 tools/course_checks/r02-t044.py
python3 tools/course_checks/r02-t044.py --self-test
```

The checker reads only the `Cryptocurrency` section of `README.md`, checks the assigned Coinlayer, 0x, and 1inch rows, and prints their source line numbers with Auth, HTTPS, and CORS values. It exits nonzero if an assigned row is missing or any required metadata field is empty or invalid. The self-test uses offline fixtures, including a row with a missing required CORS value.

Evidence-backed corrections in this task set 0x Auth to `apiKey`, Coinlayer CORS to `Yes`, and 1inch CORS to `Yes`. The CORS observations came from single OPTIONS preflight requests to the documented API endpoints; no API credentials or data requests were used. Full evidence is saved in `work/R02-T044/expected/metadata-evidence.md`.
