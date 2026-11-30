# r02-t025: metadata verification - Social

## Required fields

| Line | API | Auth | HTTPS | CORS | Field check |
|---|---|---|---|---|---|
| 2539 | 4chan | No | Yes | Yes | OK |
| 2540 | API Direct | apiKey | Yes | Yes | OK |
| 2541 | Ayrshare | apiKey | Yes | Yes | OK |

## Evidence table

| API | Field | Catalogue | Observed (official docs) | Proposed | Decision | Source URL |
|---|---|---|---|---|---|---|
| 4chan | auth | No | Documentation specifies 4chan's read-only JSON API requires no authentication. | No | no change: catalogue matches documentation | https://github.com/4chan/4chan-API |
| 4chan | https | Yes | Endpoints exclusively serve JSON via HTTPS protocols (e.g., https://a.4cdn.org/). | Yes | no change: catalogue matches documentation | https://github.com/4chan/4chan-API |
| 4chan | cors | Yes | Documentation confirms CORS is supported from origins boards.4chan.org or boards.4channel.org. | Yes | no change: catalogue matches documentation | https://github.com/4chan/4chan-API |
| API Direct | auth | apiKey | Official documentation specifies API key authentication via Authorization header or token query. | apiKey | no change: catalogue matches documentation | https://apidirect.io/docs |
| API Direct | https | Yes | Documentation and endpoints are served over HTTPS. | Yes | no change: catalogue matches documentation | https://apidirect.io/docs |
| API Direct | cors | Yes | Endpoints support cross-origin requests for web client integrations (CORS: Yes). | Yes | no change: catalogue matches documentation | https://apidirect.io/docs |
| Ayrshare | auth | apiKey | Official API documentation requires API key authentication via Bearer token header. | apiKey | no change: catalogue matches documentation | https://www.ayrshare.com |
| Ayrshare | https | Yes | All API endpoints (https://app.ayrshare.com/api/...) and docs are HTTPS. | Yes | no change: catalogue matches documentation | https://www.ayrshare.com |
| Ayrshare | cors | Yes | Ayrshare endpoints support CORS for frontend browser requests. | Yes | no change: catalogue matches documentation | https://www.ayrshare.com |
