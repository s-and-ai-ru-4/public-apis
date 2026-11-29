# Fixture catalogue for r02-t052

### Anti-Malware
API | Description | Auth | HTTPS | CORS |
|:---|:---|:---|:---|:---|
| [AbuseIPDB](https://docs.abuseipdb.com/) | IP/domain/URL reputation | `apiKey` | Yes | Unknown |
| [AlienVault Open Threat Exchange (OTX)](https://otx.alienvault.com/api) | IP/domain/URL reputation | `apiKey` | Yes | Unknown |
| [CAPEsandbox](https://capev2.readthedocs.io/en/latest/usage/api.html) | Malware execution and analysis | `apiKey` | Yes | Unknown |
| [Anchor Auth](https://anchor.example.org/docs#v1-auth) | Authentication endpoint documentation | `apiKey` | Yes | Yes |
| [Anchor Scan](https://anchor.example.org/docs#v2-scan) | Scanning endpoint documentation | `apiKey` | Yes | Yes |
| [Docs A](https://Docs.Example.ORG:443/api/) | Primary threat intel docs | `apiKey` | Yes | Unknown |
| [Docs B](https://docs.example.org/api) | Duplicate with lowercase host and no trailing slash | `apiKey` | Yes | Unknown |
| [Query Hash](https://query.example.org/check?mode=hash) | Hash lookup endpoint | No | Yes | Yes |
| [Query URL](https://query.example.org/check?mode=url) | URL lookup endpoint | No | Yes | Yes |
| [Scanner Primary](https://example.org/scanner) | Malware scanner primary entry | `apiKey` | Yes | Unknown |
| [Scanner Mirror](https://example.org/scanner) | Exact duplicate URL entry | `apiKey` | Yes | Unknown |
