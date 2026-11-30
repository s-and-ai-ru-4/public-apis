# R02-T036 — Make checks work offline: Vehicle (task 3 of 5)

**Student:** Hemant Kumar (2601010153) · **Source:** `README.md` at the pinned commit `2676ca49`, line 2651
**Check:** `python3 tools/course_checks/r02-t036.py --self-test`, a unittest suite with 5 tests and 21 fixture rows. It exits 0 ([self-test.log](self-test.log)).

## Proof that it runs with the network disabled

1. **Inside the suite.** `--self-test` replaces `socket.connect`, `create_connection`, `getaddrinfo` and `gethostbyname` with a guard that raises `NetworkDisabled`. The test `test_network_guard_is_active` proves the guard is on.
2. **At the operating-system level.** [self-test-no-network.log](self-test-no-network.log) records the same suite under `unshare -rn`, a namespace with no network interfaces at all. Even a plain `socket.create_connection` fails there with `Network is unreachable`. The suite still passes.

## Expected outcomes ([fixtures/r02-t036/expected.json](../../tools/course_checks/fixtures/r02-t036/expected.json))

| Group | Rows | Expected |
|---|---|---|
| Valid rows | the three selected entries (Auto Body Shop Directory, Bike Reliability, BoltPatternHQ), and a row with non-ASCII text (`Fundação … Econômicas`) | VALID |
| Unusual URL characters accepted | `#!` fragment (Kelley Blue Book), balanced `()` in the URL, a query string with `&`, `%C3%BC` percent-encoding, a non-ASCII host | VALID, with the URL parsed exactly |
| Unusual URL characters rejected | a raw `\|` in the URL (it splits the GFM table), a space in the URL | INVALID |
| Malformed rows | no scheme, title not a link, 4 columns, 6 columns, no closing pipe, `ApiKey` (wrong case), `apiKey` without backticks, CORS `Maybe`, bad padding, description over 100 characters | INVALID, each with its expected error message |

## Real section ([check-output.md](check-output.md))

All 18 Vehicle rows at the pinned commit are VALID.

The optional `--live` probe is informational only. It never removes a link.
