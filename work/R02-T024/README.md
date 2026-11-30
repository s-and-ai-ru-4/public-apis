# R02-T024 — Check category placement: Email (Task 2 of 5)

**Student:** Turanya (`2601010370`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Email` at L980) and current `HEAD` (L1113)
**Check:** `python3 tools/course_checks/r02-t024.py --self-test` — **17/17 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Selected entries

| Line (pinned) | Line (HEAD) | API | URL | Status | Subject terms found |
|---|---|---|---|---|---|
| 983 | 1116 | mailboxlayer | `https://mailboxlayer.com?utm_source=Github&utm_medium=Referral&utm_campaign=Public-apis-repo-Best-sellers` | `KEEP` | email |
| 984 | 1118 | AGPC Domain Check | `https://guild.tradeuniquecapital.com/api` | `KEEP` | spf, dkim, dmarc, mx |
| 985 | 1120 | Atomic Mail | `https://atomic-mail.github.io/atomic-mail-agentic/` | `KEEP` | email, mail, inbox, jmap |

All three selected entries belong in `Email` (`KEEP`). No category move or catalogue edit is needed.

## Live request verification

Each selected entry was verified with a low-concurrency HTTP request with a 10-second timeout:
- `mailboxlayer`: HTTP 200.
- `Atomic Mail`: HTTP 200 (redirects to `http://docs.atomicmail.ai/`).
- `AGPC Domain Check`: Attempted with 10s timeout; experienced an SSL protocol reset, but retained in accordance with the rule: *No link is removed solely because a single automated request failed.*

## Fixture verification

`tools/course_checks/fixtures/r02-t024/misplaced.md` and `decisions.json` verify:
- Deliberately misplaced `Open Weather Fixture` in `Email` is moved to `Weather` citing its documented subject and source URL.
- Proposed moves cite the resource's actual subject and source URL.
- Valid Email entries (`mailboxlayer`, `AGPC Domain Check`, `Atomic Mail`, `Disify`, `Kickbox`) are preserved as `KEEP`.
- Off-topic entry without an evidence-backed decision (`Mystery Feed`) is marked `REVIEW`, never moved by keywords alone.
- Email entries mentioning other keywords (`Weather Email Alerts`) are not reclassified by keywords.
- Decisions lacking a source URL (`Unsourced Fixture`) are rejected.
- Repeated category headings (`### Email`) are detected.
- Headings missing from the Index and Index items without headings are flagged.
- Duplicate entries (`Kickbox`) within the section are reported.
- No check removes or deletes a link.
