[
  {
    "line_number": 247,
    "category": "Anime",
    "api_name": "AniAPI",
    "observed_facts": {
      "source_line": "247",
      "link_present": "true",
      "url_scheme": "https",
      "schema_valid": "true"
    },
    "before_metadata": {
      "url": "https://aniapi.com/docs/",
      "description": "Anime discovery, streaming & syncing with trackers",
      "auth": "`OAuth`",
      "https": "Yes",
      "cors": "Yes"
    },
    "after_metadata": {
      "url": "https://aniapi.com/docs/",
      "description": "Anime discovery, streaming & syncing with trackers",
      "auth": "`OAuth`",
      "https": "Yes",
      "cors": "Yes"
    },
    "manual_decision": "KEEP_WITH_NOTE",
    "recommendation": "Retain entry; do not remove solely due to transient automated HTTP failure without multi-run confirmation.",
    "status": "PASS",
    "issues": []
  },
  {
    "line_number": 248,
    "category": "Anime",
    "api_name": "AniDB",
    "observed_facts": {
      "source_line": "248",
      "link_present": "true",
      "url_scheme": "https",
      "schema_valid": "true"
    },
    "before_metadata": {
      "url": "https://wiki.anidb.net/HTTP_API_Definition",
      "description": "Anime Database",
      "auth": "`apiKey`",
      "https": "No",
      "cors": "Unknown"
    },
    "after_metadata": {
      "url": "https://wiki.anidb.net/HTTP_API_Definition",
      "description": "Anime Database",
      "auth": "`apiKey`",
      "https": "No",
      "cors": "Unknown"
    },
    "manual_decision": "KEEP",
    "recommendation": "Retain entry; HTTP API documentation on AniDB wiki is canonical and matches table metadata.",
    "status": "PASS",
    "issues": []
  },
  {
    "line_number": 249,
    "category": "Anime",
    "api_name": "AniList",
    "observed_facts": {
      "source_line": "249",
      "link_present": "true",
      "url_scheme": "https",
      "schema_valid": "true"
    },
    "before_metadata": {
      "url": "https://github.com/AniList/ApiV2-GraphQL-Docs",
      "description": "Anime discovery & tracking",
      "auth": "`OAuth`",
      "https": "Yes",
      "cors": "Unknown"
    },
    "after_metadata": {
      "url": "https://github.com/AniList/ApiV2-GraphQL-Docs",
      "description": "Anime discovery & tracking",
      "auth": "`OAuth`",
      "https": "Yes",
      "cors": "Unknown"
    },
    "manual_decision": "KEEP",
    "recommendation": "Retain entry; official GraphQL API v2 docs repository is active and matches table metadata.",
    "status": "PASS",
    "issues": []
  }
]
Exit code: 0
