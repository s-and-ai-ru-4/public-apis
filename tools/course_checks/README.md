# Course Check: R02-T050 (Redirect Verification — Anti-Malware)

**Student:** Akshat Kumar (`2601010018`)
**Issue:** `s-and-ai-ru-4/public-apis#10`
**Section:** `### Anti-Malware` in `README.md`
**Selected entries:**
- `AbuseIPDB`: `https://docs.abuseipdb.com/`
- `AlienVault Open Threat Exchange (OTX)`: `https://otx.alienvault.com/api`
- `CAPEsandbox`: `https://capev2.readthedocs.io/en/latest/usage/api.html`

## Running

```bash
python3 tools/course_checks/r02-t050.py --self-test
python3 tools/course_checks/r02-t050.py --rev 2676ca49d557ef14a0f478311506dae947639028
python3 tools/course_checks/r02-t050.py --live --max-hops 5 --timeout 8
```

Uses Python 3 standard library only; no API keys required.
