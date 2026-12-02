### Environment
API | Description | Auth | HTTPS | CORS |
|:---|:---|:---|:---|:---|
| [AirNow](https://docs.airnowapi.org/) | US EPA air quality data and forecasts | `apiKey` | Yes | Yes |
| [AirNow Mirror](https://DOCS.AIRNOWAPI.ORG:443) | Normalized duplicate of AirNow (scheme/host case + default port + slash) | `apiKey` | Yes | Yes |
| [AirNow Exact](https://docs.airnowapi.org/) | Exact duplicate URL of AirNow | `apiKey` | Yes | Yes |
| [BreezoMeter Pollen](https://docs.breezometer.com/api-documentation/pollen-api/v2/) | Daily Forecast pollen conditions data for a specific location | `apiKey` | Yes | Unknown |
| [Calendrier Tempo](https://www.calendrier-tempo.fr/api-tempo) | French EDF Tempo tariff: today's and tomorrow's colour, kWh prices and 15-day colour forecasts | No | Yes | Yes |
| [Env Query A](https://api.example.org/data?dataset=air) | Query-dependent air endpoint | No | Yes | Yes |
| [Env Query B](https://api.example.org/data?dataset=water) | Query-dependent water endpoint (must stay distinct) | No | Yes | Yes |
| [Env Anchor A](https://docs.example.org/guide#air-quality) | Meaningful fragment #air-quality | No | Yes | Yes |
| [Env Anchor B](https://docs.example.org/guide#pollen-index) | Meaningful fragment #pollen-index (must stay distinct) | No | Yes | Yes |
