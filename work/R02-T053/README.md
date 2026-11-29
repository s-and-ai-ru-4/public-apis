# R02-T053 — Check category placement: Phone (Task 2 of 5)

**Student:** Akshat Kumar (`2601010018`)
**Source:** `README.md` at pinned commit `2676ca49d557ef14a0f478311506dae947639028` (section `### Phone` at L2037) and current `HEAD` (L2263)
**Check:** `python3 tools/course_checks/r02-t053.py --self-test` — **17/17 checks passed**, exit `0` ([self-test.txt](self-test.txt))

## Selected entries

| Line (pinned) | Line (HEAD) | API | Subject (verified) | Decision |
|---|---|---|---|---|
| 2040 | 2267 | Numlookup | Phone number validation & carrier lookup API (`https://numlookupapi.com`) | Keep in **Phone** |
| 2041 | 2268 | Numverify | Phone number validation API (`https://numverify.com`) | Keep in **Phone** |
| 2042 | 2269 | Cloudmersive Validate | International phone number validation API (`https://cloudmersive.com/phone-number-validation-API`) | Keep in **Phone** |

All three selected entries belong in **Phone**; no category move is proposed.

## Whole-section results ([check-output.md](check-output.md))

- No entries in the `Phone` section required `REVIEW` or `MOVE`.
- No repeated `### Phone` headings, no missing Index links, and no duplicate API entries in the section.
- Note (ordering observation, not a placement error): `Cloudmersive Validate` appears after `Numverify` in `### Phone`.

## Fixture verification

`tools/course_checks/fixtures/r02-t053/misplaced.md` and `decisions.json` verify:
- A deliberately misplaced Weather entry becomes `MOVE -> Weather` only when `decisions.json` cites its actual subject and `source_url`.
- `Weather SMS Phone` stays `KEEP` in `Phone` (keywords like `weather` do not trigger reclassification).
- `Mystery Feed` without a decision stays `REVIEW` (never `MOVE`).
- `Unsourced Fixture` with an empty `source_url` is rejected.
- Repeated headings (`### Phone`), headings missing from the Index (`### Orphans`), Index items without a heading (`Ghost`), and duplicate rows (`Veriphone`) are all flagged.
