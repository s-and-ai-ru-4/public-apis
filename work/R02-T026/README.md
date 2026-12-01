# R02-T026 — Make checks work offline: Development (Task 4 of 5)

**Student:** Turanya (`2601010370`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Development` at L663) and current `HEAD` (L749)
**Check:** `python3 tools/course_checks/r02-t026.py --self-test` — **5/5 unittest tests passed** over 22 fixture rows with sockets and DNS disabled, exit `0` ([self-test.txt](self-test.txt))

## Proof that checks work offline

`--self-test` executes inside a `network_disabled()` context manager that replaces `socket.socket.connect`, `socket.socket.connect_ex`, `socket.create_connection`, `socket.getaddrinfo`, and `socket.gethostbyname` with a guard raising `NetworkDisabled`. `test_network_guard_is_active` verifies that any `urllib.request.urlopen` call immediately fails with `NetworkDisabled`.

## Selected entries

| Line (pinned) | Line (HEAD) | API | URL | Outcome |
|---|---|---|---|---|
| 666 | 753 | Userstack | `https://userstack.com/?utm_source=Github&utm_medium=Referral&utm_campaign=Public-apis-repo-Best-sellers` | `VALID` |
| 667 | 754 | 24 Pull Requests | `https://24pullrequests.com/api` | `VALID` |
| 668 | 755 | Aether Bridge | `https://a-to-mind.com` | `VALID` |

All three selected entries parse and validate as `VALID`. Note that in `### Development`, an unrelated row (`ReqRes` at L833 pinned / L939 HEAD) contains a trailing space inside its Markdown URL `(https://reqres.in/ )`; `README.md` was left unchanged per task instructions since the selected entries are valid.

## Optional live probe (`--live`)

`python3 tools/course_checks/r02-t026.py --live` is informational only (10s timeout, sequential over the 3 selected entries):
- `Userstack`: HTTP 200
- `24 Pull Requests`: HTTP 200 (on initial check) / SSL handshake timeout (on subsequent probe)
- `Aether Bridge`: SSL handshake timeout (on initial check) / HTTP 200 (on subsequent probe)

No link is removed solely because a single automated request failed.

## Fixture verification ([expected.json](../../tools/course_checks/fixtures/r02-t026/expected.json))

`tools/course_checks/fixtures/r02-t026/development.md` and `expected.json` define explicit expected outcomes for 22 rows:
- **Valid rows (4):** the 3 selected entries (`Userstack` with query parameters, `24 Pull Requests`, `Aether Bridge`) and a non-ASCII row (`API Grátis`).
- **Unusual URL characters accepted (5):** hash-bang fragment (`#!/v1/auth`), balanced parentheses (`API_(computing)`), query string with `&`, percent-encoding (`%C3%BC`), and non-ASCII IDN host (`例え.jp`).
- **Unusual URL characters rejected (3):** raw pipe (`|`) in URL, space inside URL, and trailing space inside link parentheses.
- **Malformed rows (10):** missing `http(s)` scheme, non-link title, 4 columns, 6 columns, missing closing pipe, invalid Auth case (`ApiKey`), Auth missing backticks, invalid CORS (`Maybe`), bad cell padding, and description exceeding 100 characters.
