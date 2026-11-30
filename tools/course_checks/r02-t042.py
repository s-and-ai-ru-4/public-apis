import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, urlunsplit

TARGET_NAMES = (
    "10ML Fragrance Index",
    "221",
    "49 Gallery Historical Data",
)

URL_PATTERN = re.compile(r"https?://[^\s\])]+")
FIXTURE_DIR = Path(__file__).resolve().parents[2] / "work" / "R02-T042" / "fixtures"


def normalize_url(url):
    parts = urlsplit(url)
    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path,
        parts.query,
        parts.fragment,
    ))


def find_target_urls():
    readme = Path("README.md")
    urls_by_normalized_url = {}

    for line_number, line in enumerate(readme.read_text().splitlines(), start=1):
        if any(name.lower() in line.lower() for name in TARGET_NAMES):
            urls = list(dict.fromkeys(URL_PATTERN.findall(line)))
            for url in urls:
                key = normalize_url(url)
                urls_by_normalized_url.setdefault(key, []).append((url, line_number))

    return urls_by_normalized_url


def self_test():
    case_count = 0

    for fixture_path in sorted(FIXTURE_DIR.glob("*.json")):
        fixture = json.loads(fixture_path.read_text())

        for case in fixture["cases"]:
            actual = normalize_url(case["first"]) == normalize_url(case["second"])
            expected = case["expected_duplicate"]
            assert actual == expected, f"Failed: {fixture_path.name}: {case['name']}"
            case_count += 1

    print(f"Self-test passed ({case_count} fixture cases).")


def main():
    urls_by_normalized_url = find_target_urls()
    duplicates_found = False

    for matches in urls_by_normalized_url.values():
        for url, line_number in matches:
            print(f"Checked line {line_number}: {url}")

        if len(matches) > 1:
            print(f"Possible duplicate: {matches}")
            duplicates_found = True

    if not duplicates_found:
        print("No possible duplicates found among the assigned entries.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    else:
        main()
