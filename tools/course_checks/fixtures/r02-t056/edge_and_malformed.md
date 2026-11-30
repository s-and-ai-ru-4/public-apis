### Finance

| API | Description | Auth | HTTPS | CORS |
| :--- | :--- | :--- | :--- | :--- |
| [QueryEdge](https://example.com/v1/quote?symbol=INFY.NS&range=1y&lang=en-IN#top) | Query and fragment URL | `apiKey` | Yes | Yes |
| [BrokenColumns](https://example.com/bad) | Missing CORS column | `apiKey` | Yes |
| [BadScheme](ftp://example.com/data) | Non-http scheme | No | Yes | Unknown |
