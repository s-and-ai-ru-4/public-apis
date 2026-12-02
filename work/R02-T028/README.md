# Work Evidence — R02-T028 (Ordering & Formatting: News)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#27`
- **Section:** `### News` (`README.md#L2060` at `HEAD`, `#L1851` at pinned `2676ca49`)

## Selected Entries & Section Findings

| Entry | Line (`HEAD`) | Row Formatting | Ordering Status |
| --- | --- | --- | --- |
| Mediastack | 2063 | Valid (5 cols, 1-space padding, 51-char desc, `` `apiKey` `` / `Yes` / `Unknown`) | Out of alphabetical order (`M` appears before `Associated Press` at L2064; belongs between `MarketAux` L2074 and `New York Times` L2075). Note: URL carries `utm_campaign=Public-apis-repo-Best-sellers` (upstream sponsor pin, same pattern as `Coinlayer`/`Currencylayer`). |
| Associated Press | 2064 | Valid | In order relative to `Chronicling America` |
| Chronicling America | 2065 | Valid | In order (note: live check gets Cloudflare HTTP 403 on `loc.gov`; kept per policy) |

Proposed documented alphabetical order places `Mediastack` immediately after `MarketAux` (L2074) and before `New York Times` (L2075) with the Markdown row preserved verbatim; `README.md` itself is left unedited so upstream sponsor pinning is not disrupted without maintainer approval.

## Offline Fixtures

- `valid_non_english.md`: passes validation and preserves UTF-8 non-English titles (`Le Monde Édition`, `日本語ニュース`) and query/fragment Markdown links.
- `malformed.md`: rejects broken link syntax (L9), missing 5th column (L10), and invalid title/description/Auth/HTTPS/CORS (L11) with exact source line numbers.
- `unordered.md`: detects out-of-order `Mediastack` (L8) and emits a proposed reorder obeying `CONTRIBUTING.md` alphabetical order.

## Checks

- `python3 tools/course_checks/r02-t028.py --self-test` -> 4/4 tests passed (exit 0).
- Failing assertion verified to exit non-zero (exit 1).
