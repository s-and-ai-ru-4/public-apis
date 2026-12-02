# Maintenance Pass Report — R02-T030 (### Animals, line 212)

- Source: `working-tree`
- Mode: `offline-fixture`
- Observation date: `2026-12-03`

## Before / After Metadata

| Line | API | Before (Auth / HTTPS / CORS) | After (Auth / HTTPS / CORS) | Changed |
| --- | --- | --- | --- | --- |
| L215 | Axolotl | No / Yes / No | No / Yes / No | No |
| L216 | Breed Health Score | No / Yes / No | No / Yes / No | No |
| L217 | Cat Facts | No / Yes / No | No / Yes / No | No |

## Observed Facts

- **L215 Axolotl** (`https://theaxolotlapi.netlify.app/`): status=`200`, error=`None` — HTTP 200 OK; specification page states 'Axolotl does not requires an API Key', 'Axolotl supports HTTPS', and 'Axolotl does not have CORS support for entry'.
- **L216 Breed Health Score** (`https://breedhealthscore.com/developers/`): status=`None`, error=`TLS_HANDSHAKE_TIMEOUT` — DNS resolved (172.67.218.220, 104.21.45.206); TLS handshake timed out after 10s (curl exit 28).
- **L217 Cat Facts** (`https://alexwohlbruck.github.io/cat-facts/`): status=`200`, error=`None` — HTTP 200 OK; /docs/ documents public keyless /facts endpoint on https://cat-fact.herokuapp.com (manual login only for /users); GitHub Pages doc host sends ACAO: *.

## Recommendations & Manual Decisions

- **L215 Axolotl**: `KEEP_NO_CHANGE` (reviewer: Saksham Kumar (2601010311)) — Official specification page confirms Auth=No, HTTPS=Yes, CORS=No.
- **L216 Breed Health Score**: `HOLD_UNVERIFIED_TIMEOUT` (reviewer: Saksham Kumar (2601010311)) — DNS resolves to Cloudflare edge IPs, but automated TLS handshake timed out. Per policy, never remove a link solely because a single automated request failed.
- **L217 Cat Facts**: `KEEP_NO_CHANGE` (reviewer: Saksham Kumar (2601010311)) — Documentation site and /facts endpoint spec confirm free keyless access over HTTPS; catalogue metadata remains valid.
