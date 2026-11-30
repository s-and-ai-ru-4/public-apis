# R02-T039 access evidence

Reviewed 2026-12-01. No API credentials were created or saved. A single unauthenticated GET to the official successor endpoint `/api/books` was used to confirm current public data access. Its response does not establish terms for every endpoint.

| README line | Entry | Official source | Observed access facts | Proposed catalogue description |
|---:|---|---|---|---|
| 385 | A Bíblia Digital | https://github.com/omarciovsena/abibliadigital | Original maintainer says the original site and APIs were disabled 2026-08-01. Historical README says unauthenticated use was limited to 20 requests/hour/IP and a user token made requests unlimited and free. Current terms for this original service are unverified. | Bible REST API; original provider announced an Aug 2026 shutdown; current access unverified |
| 385 | A Bíblia Digital successor context | https://github.com/omarcoscardoso/abibliadigital-api-br | A distinct reimplementation says it continues the original project, is 100% free, and documents public GET endpoints. Unauthenticated `GET https://abibliadigital.api.br/api/books` returned HTTP 200 JSON on 2026-12-01. | No replacement of the assigned original link; successor is noted separately from the original provider. |
| 386 | Amanah Sunnah | https://sunnah.amanahagent.cloud/developers | Every request requires `X-API-Key`; key is free, requested with app name and email, then sent by email. Docs state no billing, rate limits, or usage caps. HTTPS REST API; no special environment documented. | Free API, no usage caps; requires a free API key issued by email |
| 388 | Bhagavad Gita | https://docs.bhagavadgitaapi.in/ | The linked domain currently presents a page saying it may be for sale and provides no API usage, registration, payment, or environment requirements. Requirements remain unverified; no failure of a single request was used to call the API broken. | Gita translations in Sanskrit, English and Hindi; access requirements unverified |

The Bhagavad Gita Auth/HTTPS/CORS cells were preserved because no current official documentation supports a replacement value. The description and audit report explicitly mark access requirements unverified.
