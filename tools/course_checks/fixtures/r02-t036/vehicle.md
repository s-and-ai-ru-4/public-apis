# Fixture catalogue for r02-t036

### Vehicle
API | Description | Auth | HTTPS | CORS |
|:---|:---|:---|:---|:---|
| [Auto Body Shop Directory](https://autobodyshopnear.com/developers/body-shop-api) | Find auto body shops by ZIP code, city, location, or profile | No | Yes | No |
| [Bike Reliability](https://bikereliability.co.uk/developers) | UK motorcycle reliability ranked by first-time MOT pass rates | No | Yes | Yes |
| [BoltPatternHQ](https://boltpatternhq.com/mcp/) | Vehicle wheel fitment, bolt pattern (PCD), offset, and center bore specifications | No | Yes | Yes |
| [Brazilian Vehicles and Prices](https://deividfortuna.github.io/fipe/) | Vehicles information from Fundação Instituto de Pesquisas Econômicas - Fipe | No | Yes | No |
| [Kelley Blue Book](http://developer.kbb.com/#!/data/1-Default) | Vehicle info, pricing, configuration, plus much more | `apiKey` | Yes | No |
| [Bolt Circle Wiki](https://en.wikipedia.org/wiki/Bolt_circle_(wheel)) | Reference fixture with parentheses inside the URL | No | Yes | Unknown |
| [Query Fixture](https://example.org/api?make=VW&model=Golf&utm_source=Github) | Query string with ampersands | No | Yes | Unknown |
| [Encoded Fixture](https://example.org/fahrzeug/%C3%BCbersicht) | Percent-encoded path | No | Yes | Unknown |
| [IDN Fixture](https://車.example.jp/api) | Internationalised domain name | No | Yes | Unknown |
| [Pipe Fixture](https://example.org/a|b) | Raw pipe inside the URL | No | Yes | Unknown |
| [Space Fixture](https://example.org/my api) | Space inside the URL | No | Yes | Unknown |
| [No Scheme](www.example.org/api) | URL without http(s) scheme | No | Yes | Unknown |
| Plain Title | Title is not a link | No | Yes | Unknown |
| [Four Columns](https://example.org/four) | Missing the CORS column | No | Yes |
| [Six Columns](https://example.org/six) | Extra column | No | Yes | Yes | Extra |
| [No Closing Pipe](https://example.org/open) | Row without trailing pipe | No | Yes | Yes
| [Bad Auth](https://example.org/auth) | Auth value with wrong case | `ApiKey` | Yes | Yes |
| [Bare Auth](https://example.org/bare) | Auth value without backticks | apiKey | Yes | Yes |
| [Bad Cors](https://example.org/cors) | CORS value outside the allowed set | No | Yes | Maybe |
|  [Padding](https://example.org/pad) | Two spaces before the title |No | Yes | Yes |
| [Long Description](https://example.org/long) | Vehicle data Vehicle data Vehicle data Vehicle data Vehicle data Vehicle data Vehicle data Vehicle data Vehicle data end | No | Yes | Yes |
