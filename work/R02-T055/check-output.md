# r02-t055: metadata verification - Sports & Fitness

## Required fields

| Line | API | Auth | HTTPS | CORS | Field check |
|---|---|---|---|---|---|
| 2355 | 5DollarFootball | apiKey | Yes | Yes | OK |
| 2356 | AcesAPI | apiKey | Yes | Yes | OK |
| 2357 | API-FOOTBALL | apiKey | Yes | Yes | OK |

## Evidence table

| API | Field | Catalogue | Observed (official docs) | Proposed | Decision | Source URL |
|---|---|---|---|---|---|---|
| 5DollarFootball | auth | apiKey | Docs example: Authorization: Bearer fb_live_your_key; 401 JSON requires Authorization: Bearer header | apiKey | no change: catalogue matches documentation | https://5dollarfootballapi.com/ |
| 5DollarFootball | https | Yes | Docs and API base URL https://api.5dollarfootballapi.com/v1/ are served over HTTPS | Yes | no change: catalogue matches documentation | https://5dollarfootballapi.com/ |
| 5DollarFootball | cors | Yes | Response header includes access-control-allow-origin: * | Yes | no change: catalogue matches documentation | https://api.5dollarfootballapi.com/v1/fixtures?status=live |
| AcesAPI | auth | apiKey | Docs specify x-api-key header (or Authorization: Bearer) with free-tier API key | apiKey | no change: catalogue matches documentation | https://acesapi.com/docs |
| AcesAPI | https | Yes | Docs and endpoint https://mcp.acesapi.com/v1/ are served over HTTPS | Yes | no change: catalogue matches documentation | https://acesapi.com/docs |
| AcesAPI | cors | Yes | Both docs and https://mcp.acesapi.com/v1/list_tournaments return access-control-allow-origin: * | Yes | no change: catalogue matches documentation | https://acesapi.com/docs |
| API-FOOTBALL | auth | apiKey | Endpoint https://v3.football.api-sports.io/status returns 'Missing application key, Check our documentation on how to add your API key in headers.' (x-apisports-key) | apiKey | no change: catalogue matches documentation | https://www.api-football.com/documentation-v3 |
| API-FOOTBALL | https | Yes | Documentation and API endpoint https://v3.football.api-sports.io/status are served over HTTPS | Yes | no change: catalogue matches documentation | https://www.api-football.com/documentation-v3 |
| API-FOOTBALL | cors | Yes | OPTIONS preflight returns HTTP/2 204 with access-control-allow-origin: * and x-apisports-key allowed | Yes | no change: catalogue matches documentation | https://v3.football.api-sports.io/status |
