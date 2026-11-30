# R02-T038 — Check the list's formatting: Science & Math (task 5 of 5)

**Student:** Hemant Kumar (2601010153) · **Source:** `README.md` at the pinned commit `2676ca49`, line 2110
**Check:** `python3 tools/course_checks/r02-t038.py --self-test`, which passes 19/19 and exits 0 ([self-test.log](self-test.log))

## Selected entries

| Line | API | Result |
|---|---|---|
| 2113 | arcsecond.io | Valid row. **Warning:** the name contains a TLD (`.io`), which CONTRIBUTING.md asks contributors to drop. `arcsecond.io` is the project's own brand, so this is left for review, not changed |
| 2114 | arXiv | Valid row, correctly ordered after `arcsecond.io` (`ARC` < `ARX`) |
| 2115 | Botlero | Valid row |

## Section findings ([check-output.md](check-output.md))

The section has 60 rows. Its heading, Index entry, table header, separator and "Back to Index" link are all correct. Two **ordering errors** were found, and the repository's own `scripts/validate/format.py` agrees: it reports "Science & Math category is not alphabetical order".

| Line | Problem |
|---|---|
| L2140 | `NASA ADS` must come before `NASA InSight` |
| L2151 | `Open Ephemeris` must come before `OpenAlex` (a space sorts before a letter) |

**Proposed edit:** move the two rows; the text of each row stays unchanged.

```diff
 | [NASA](https://api.nasa.gov) | NASA data, including imagery | No | Yes | No |
+| [NASA ADS](https://ui.adsabs.harvard.edu/help/api/api-docs.html) | NASA Astrophysics Data System | `OAuth` | Yes | Yes |
 | [NASA InSight](https://api.nasa.gov/) | Mars weather data from InSight lander | `apiKey` | Yes | Yes |
-| [NASA ADS](https://ui.adsabs.harvard.edu/help/api/api-docs.html) | NASA Astrophysics Data System | `OAuth` | Yes | Yes |
 ...
 | [Oliver's mTOR Atlas](https://mtor-atlas.org/api/) | Curated mTOR research: ... | No | Yes | Yes |
+| [Open Ephemeris](https://openephemeris.com/docs) | Sub-arcsecond planetary positions, ... | `apiKey` | Yes | No |
 | [Open Notify](http://open-notify.org/Open-Notify-API/) | ISS astronauts, current location, etc | No | No | No |
 ...
 | [OpenAlex](https://docs.openalex.org/) | Open catalog of scholarly works, ... | No | Yes | Yes |
-| [Open Ephemeris](https://openephemeris.com/docs) | Sub-arcsecond planetary positions, ... | `apiKey` | Yes | No |
```

The other advisory warnings are TLDs in `inspirehep.net` (L2126) and `MyGene.info` (L2137). These are official brand names, so the check records them and changes nothing.

## Fixtures

* **`malformed.md`** has one deliberate error per line. Each is rejected **with its source line**: bad padding (L8), 4 columns (L9), trailing `.` (L10), lowercase start (L11), title not a link (L12), invalid Auth `Token` (L13), name ending in " API" (L14). It also has a bad separator row (L7) and a heading missing from the Index.
* **`valid.md`** has non-English text (`Ångström`, `数学定数`, `π e φ`) and a link with `()` in it. It passes with no errors.
* **`unordered.md`** produces a re-ordering that moves rows byte for byte. The non-English text and the Markdown links survive.
