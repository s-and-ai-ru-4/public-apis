# R02-T034 — Check category placement: Jobs (task 1 of 5)

**Student:** Hemant Kumar (2601010153) · **Source:** `README.md` at the pinned commit `2676ca49`, line 1696
**Check:** `python3 tools/course_checks/r02-t034.py --self-test`, which passes 17/17 and exits 0 ([self-test.log](self-test.log))

## Selected entries

| Line | API | Subject (from the catalogue row and the linked docs) | Decision |
|---|---|---|---|
| 1699 | AI Dev Jobs | AI/ML engineering job aggregator; the link is the job board's OpenAPI spec | Keep in **Jobs** |
| 1700 | AI Trainer Work | Listings of AI-training jobs (RLHF, annotation) gathered from 20+ platforms | Keep in **Jobs** |
| 1701 | Adzuna | Job board aggregator (Adzuna developer API) | Keep in **Jobs** |

All three are about job listings, so **no move is proposed**.

## Whole-section results ([check-output.md](check-output.md))

* No entry in the 41-row Jobs section needed review: every row names a Jobs subject.
* No repeated `### Jobs` heading. Every category heading is in the Index, and every Index item has a heading.
* No API is listed twice in the section.
* Observation for task R02-T038 (ordering): the repository's validator reports Jobs as out of order. *AI Trainer Work* sorts after *Adzuna* (`AI T` > `ADZ`), and *Juju* sorts after *JobDataLake*. These are ordering issues, not placement issues, so this task does not change them.

## How the fixture proves the check works

`tools/course_checks/fixtures/r02-t034/misplaced.md` contains:

* **A deliberately misplaced weather API.** It becomes a **MOVE → Weather** only because `decisions.json` cites its actual subject and a source URL.
* **"Meteorologist Jobs".** It mentions weather but stays in Jobs, which shows the check doesn't reclassify by keyword.
* **"Mystery Data".** It has no Jobs terms, so it is marked **REVIEW** with no move.
* **A decision without a source URL.** The check rejects it.
* **A repeated `### Jobs` heading, a heading missing from the Index, and an Index item with no heading.** The check flags all three.
* **A duplicated row.** The check reports it.
