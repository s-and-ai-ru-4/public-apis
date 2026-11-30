# R02-T035 — Verify entry metadata: News (task 2 of 5)

**Student:** Hemant Kumar (2601010153) · **Source:** `README.md` at the pinned commit `2676ca49`, line 1851
**Check:** `python3 tools/course_checks/r02-t035.py --self-test`, which passes 14/14 and exits 0 ([self-test.log](self-test.log))
**Evidence data:** [evidence.json](evidence.json) · **Full generated table:** [check-output.md](check-output.md)

## Evidence table: real changes

| API | Field | Catalogue value | Observed value (official source) | Proposed value | Source URL |
|---|---|---|---|---|---|
| Chronicling America | Link | `http://chroniclingamerica.loc.gov/about/api/` | The Library of Congress says the legacy site had its own API from 2007 to 2025, and that since 2025 the collection is available only through the loc.gov API | `https://www.loc.gov/apis/additional-apis/chronicling-america-api/` | https://www.loc.gov/apis/additional-apis/chronicling-america-api/ (also https://loc.gov/ndnp/migration) |
| Chronicling America | HTTPS | `No` | The replacement loc.gov API and its documentation are served over `https://` | `Yes` | https://www.loc.gov/apis/additional-apis/chronicling-america-api/ |

Proposed row (line 1856). The old link is **replaced** with the documented new location, not removed:

```
| [Chronicling America](https://www.loc.gov/apis/additional-apis/chronicling-america-api/) | Provides access to millions of pages of historic US newspapers from the Library of Congress | No | Yes | Unknown |
```

## Fields checked with no change

| API | Field | Catalogue value | Observation | Why no change |
|---|---|---|---|---|
| Mediastack | Auth | `apiKey` | `access_key` query parameter ([docs](https://docs.apilayer.com/mediastack/docs/getting-started)) | Already correct |
| Mediastack | HTTPS | `Yes` | The [documentation](https://mediastack.com/documentation) says HTTPS needs the Standard plan, but the [signup page](https://mediastack.com/signup) lists HTTPS on the Free tier | **The sources conflict.** Testing a free key over HTTPS would settle it |
| Mediastack | CORS | `Unknown` | No statement found | Unverified |
| Associated Press | Auth / HTTPS | `apiKey` / `Yes` | Keys come from the [developer portal](https://developer.ap.org/) and are tied to an AP content licence | Already correct. Note: access seems to need a paid licence, while CONTRIBUTING.md asks for a free tier. That is for the maintainers to decide; it is not a reason to remove the entry |
| Chronicling America | Auth | `No` | The loc.gov API needs no key ([LoC guide](https://libraryofcongress.github.io/data-exploration/loc.gov%20JSON%20API/Chronicling_America/README.html)) | Already correct |
| Chronicling America | CORS | `Unknown` | No statement found | Unverified |

**How the evidence was collected (2026-11-28):** the course sandbox could not open these hosts directly: DNS lookups failed and the egress proxy refused the connections. The observations above come from search-engine extracts of the official pages listed. Before opening the upstream PR, open each source URL in a browser and confirm the quoted statement.

## Fixtures

`fixtures/r02-t035/news.md` and `evidence.json` cover the failure cases:

* A row with a missing column **fails**.
* An empty Auth cell **fails**.
* An invalid HTTPS value **fails**.
* Conflicting evidence gives no change.
* A failed request is not treated as evidence.
* Evidence without a source URL is rejected.
* An invalid proposed value is rejected.
