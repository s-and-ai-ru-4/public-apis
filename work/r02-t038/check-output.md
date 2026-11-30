# r02-t038: formatting - Science & Math

Heading at line 2110, 60 entries.

## Errors

- L2140: 'NASA ADS' must come before 'NASA InSight' (alphabetical, case-insensitive)
- L2151: 'Open Ephemeris' must come before 'OpenAlex' (alphabetical, case-insensitive)

## Warnings (advisory)

- L2113: name 'arcsecond.io' contains a TLD; CONTRIBUTING.md asks to drop it unless it is the official brand - review manually
- L2126: name 'inspirehep.net' contains a TLD; CONTRIBUTING.md asks to drop it unless it is the official brand - review manually
- L2137: name 'MyGene.info' contains a TLD; CONTRIBUTING.md asks to drop it unless it is the official brand - review manually

## Proposed edit

```diff
--- README.md (lines 2113-2172)
+++ README.md (proposed order)
@@ -26,4 +26,4 @@
 | [NASA](https://api.nasa.gov) | NASA data, including imagery | No | Yes | No |
+| [NASA ADS](https://ui.adsabs.harvard.edu/help/api/api-docs.html) | NASA Astrophysics Data System | `OAuth` | Yes | Yes |
 | [NASA InSight](https://api.nasa.gov/) | Mars weather data from InSight lander | `apiKey` | Yes | Yes |
-| [NASA ADS](https://ui.adsabs.harvard.edu/help/api/api-docs.html) | NASA Astrophysics Data System | `OAuth` | Yes | Yes |
 | [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) | Biomedical literature, sequences and gene databases | No | Yes | Yes |
@@ -35,2 +35,3 @@
 | [Oliver's mTOR Atlas](https://mtor-atlas.org/api/) | Curated mTOR research: studies by evidence type, pathway claims, open questions | No | Yes | Yes |
+| [Open Ephemeris](https://openephemeris.com/docs) | Sub-arcsecond planetary positions, natal charts, transits, and Human Design from NASA JPL DE440 | `apiKey` | Yes | No |
 | [Open Notify](http://open-notify.org/Open-Notify-API/) | ISS astronauts, current location, etc | No | No | No |
@@ -38,3 +39,2 @@
 | [OpenAlex](https://docs.openalex.org/) | Open catalog of scholarly works, authors, institutions, sources, and concepts | No | Yes | Yes |
-| [Open Ephemeris](https://openephemeris.com/docs) | Sub-arcsecond planetary positions, natal charts, transits, and Human Design from NASA JPL DE440 | `apiKey` | Yes | No |
 | [OrbitalWiki](https://orbitalwiki.com/developers) | Catalog of 16,000+ satellites merging CelesTrak, GCAT, Wikidata; free tier included | `apiKey` | Yes | Yes |
```
