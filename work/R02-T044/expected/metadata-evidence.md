# R02-T044 metadata evidence

Scope: `README.md`, Cryptocurrency section. Observations below were checked on 2026-12-01. CORS was checked with one HTTPS `OPTIONS` preflight per documented endpoint, using `Origin: https://example.com` and no API key. All three responses included `Access-Control-Allow-Origin: *`. No entry was removed.

| Entry | Field | Source | Observed value | Proposed README value |
|---|---|---|---|---|
| Coinlayer | Auth | https://docs.apilayer.com/apilayer/docs/getting-started-17 | API access key required as `access_key` | `apiKey` (already correct) |
| Coinlayer | HTTPS | https://docs.apilayer.com/coinlayer/docs/api-documentation | HTTPS encryption is supported | Yes (already correct) |
| Coinlayer | CORS | https://api.apilayer.net/coinlayer/live (OPTIONS preflight response) | `Access-Control-Allow-Origin: *` | Yes (corrected from Unknown) |
| 0x | Auth | https://docs.0x.org/api-reference/api-overview | All 0x API requests require an API key | `apiKey` (corrected from No) |
| 0x | HTTPS | https://docs.0x.org/api-reference/api-overview | API requests must use HTTPS; HTTP is rejected | Yes (already correct) |
| 0x | CORS | https://api.0x.org/swap/allowance-holder/price (OPTIONS preflight response) | `Access-Control-Allow-Origin: *` | Yes (already correct) |
| 1inch | Auth | https://business.1inch.com/portal/documentation/apis/authentication | API keys and OAuth 2.1 are supported; keys use bearer header or `apiKey` query parameter | `apiKey` (already correct; catalogue permits one auth label) |
| 1inch | HTTPS | https://business.1inch.com/portal/documentation/apis/authentication | Documented API request uses `https://api.1inch.com/...` | Yes (already correct) |
| 1inch | CORS | https://api.1inch.com/swap/v5.2/1/tokens (OPTIONS preflight response) | `Access-Control-Allow-Origin: *` | Yes (corrected from Unknown) |
