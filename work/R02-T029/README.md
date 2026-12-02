# Work Evidence — R02-T029 (Access Requirements: Documents & Productivity)

- **Student:** Saksham Kumar (`2601010311`)
- **Issue:** `s-and-ai-ru-4/public-apis#28`
- **Section:** `### Documents & Productivity` (`README.md#L1038` at `HEAD`, `#L920` at pinned `2676ca49`)
- **Observation date (UTC):** `2026-12-02` (`2026-12-03` IST)

## Access Audit Summary

| Entry | Line (`HEAD`) | README Auth / HTTPS / CORS | Verified Access & Environment Requirements | Official Citations |
| --- | --- | --- | --- | --- |
| AgentPay Doc Tools | 1041 | `No` / `Yes` / `Yes` | No signup required; pay-per-call in USDC (Base/Algorand) via `x402` v2 (`402 PAYMENT-REQUIRED` / `PAYMENT-SIGNATURE`), or optional `$0.05` trial key via `GET /credits/trial`. `Access-Control-Allow-Origin: *` confirmed. | `https://agentpay-tools.agentpay-apis.workers.dev`, `/llms.txt` |
| Airtable | 1043 | `` `apiKey` `` / `Yes` / `Unknown` | Registration required; bearer authentication via Personal Access Tokens (`Authorization: Bearer <PAT>`) or OAuth 2.0 (legacy API keys deprecated). Docs portal requires modern browser JS; `https://airtable.com/api` redirects 301 -> `https://airtable.com/developers/web`. | `https://airtable.com/developers/web/api/introduction`, `https://airtable.com/create/tokens` |
| Api2Convert | 1044 | `` `apiKey` `` / `Yes` / `Unknown` | Account registration + API key in header `x-api2convert-api-key` for `https://api.api2convert.com/v2/jobs`; credit-based paid packages or monthly subscriptions. | `https://www.api2convert.com/documentation`, `https://www.api2convert.com/pricing` |

No credentials or secrets are stored. Unavailable resources in fixtures are explicitly labelled `UNVERIFIED` rather than free or broken.

## Checks

- `python3 tools/course_checks/r02-t029.py --self-test` -> 5/5 tests passed (exit 0).
- Failing assertion verified to exit non-zero (exit 1).
- No `README.md` edits required.
