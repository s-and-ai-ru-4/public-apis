# r02-t035: metadata verification - News

## Required fields

| Line | API | Auth | HTTPS | CORS | Field check |
|---|---|---|---|---|---|
| 1854 | Mediastack | apiKey | Yes | Unknown | OK |
| 1855 | Associated Press | apiKey | Yes | Unknown | OK |
| 1856 | Chronicling America | No | No | Unknown | OK |

## Evidence table

| API | Field | Catalogue | Observed (official docs) | Proposed | Decision | Source URL |
|---|---|---|---|---|---|---|
| Mediastack | auth | apiKey | Requests authenticate with the access_key GET parameter generated for each account | apiKey | no change: catalogue matches documentation | https://docs.apilayer.com/mediastack/docs/getting-started |
| Mediastack | https | Yes | Documentation: 256-bit HTTPS needs the Standard plan or higher, free plan is HTTP only; signup page (https://mediastack.com/signup) lists HTTPS Encryption on the Free tier | - | no change: evidence is conflicting | https://mediastack.com/documentation |
| Mediastack | cors | Unknown | No CORS statement found in the documentation extract | - | no change: evidence is unverified | https://mediastack.com/documentation |
| Associated Press | auth | apiKey | API keys are issued through the AP developer portal and are tied to an AP content licence | apiKey | no change: catalogue matches documentation | https://developer.ap.org/ |
| Associated Press | https | Yes | Developer portal and documented endpoints use https:// | Yes | no change: catalogue matches documentation | https://developer.ap.org/ |
| Chronicling America | url | http://chroniclingamerica.loc.gov/about/api/ | Library of Congress: the legacy site had its own API from 2007 to 2025; from 2025 the collection is accessible exclusively via the loc.gov API (see also https://loc.gov/ndnp/migration) | https://www.loc.gov/apis/additional-apis/chronicling-america-api/ | CHANGE | https://www.loc.gov/apis/additional-apis/chronicling-america-api/ |
| Chronicling America | https | No | The replacement loc.gov API and its documentation are served over https:// | Yes | CHANGE | https://www.loc.gov/apis/additional-apis/chronicling-america-api/ |
| Chronicling America | auth | No | The loc.gov API is accessible to the public with no API key or authentication required | No | no change: catalogue matches documentation | https://libraryofcongress.github.io/data-exploration/loc.gov%20JSON%20API/Chronicling_America/README.html |
| Chronicling America | cors | Unknown | No CORS statement found | - | no change: evidence is unverified | https://www.loc.gov/apis/ |

## Proposed rows

Line 1856 (Chronicling America):

```
| [Chronicling America](https://www.loc.gov/apis/additional-apis/chronicling-america-api/) | Provides access to millions of pages of historic US newspapers from the Library of Congress | No | Yes | Unknown |
```

