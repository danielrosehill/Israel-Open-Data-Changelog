#!/usr/bin/env python3
"""Pull the full data.gov.il CKAN catalogue, newest-created first.

Writes data/catalogue.json — one array of package records, `resources` stripped
down to the few fields the changelog needs so the tracked file stays ~2 MB
rather than ~7 MB.

The portal honours `sort=metadata_created desc` and every package carries a
populated `metadata_created`, so creation order is taken straight from the API;
nothing is scraped. See docs/method.md.
"""
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

API = "https://data.gov.il/api/3/action/package_search"
ROWS = 1000  # portal's hard ceiling per request
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "catalogue.json"

# Resource fields worth keeping: format/size feed the changelog tables, the rest
# is per-resource churn that would make every rebuild a huge diff.
RESOURCE_KEEP = ("id", "name", "format", "size", "datastore_active", "created")


def get(url, attempts=4):
    for i in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if i == attempts - 1:
                raise
            wait = 2 ** i
            print(f"  retry {i + 1}/{attempts - 1} in {wait}s ({e})", file=sys.stderr)
            time.sleep(wait)


def main():
    records, start, total = [], 0, None
    while True:
        url = f"{API}?rows={ROWS}&start={start}&sort=metadata_created%20desc"
        result = get(url)["result"]
        total = result["count"]
        records.extend(result["results"])
        print(f"fetched {len(records)}/{total}", file=sys.stderr)
        start += ROWS
        if start >= total:
            break

    if len(records) != total:
        print(f"WARNING: got {len(records)} records, portal reported {total}", file=sys.stderr)

    for d in records:
        d["resources"] = [
            {k: r.get(k) for k in RESOURCE_KEEP} for r in d.get("resources", [])
        ]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as fh:
        json.dump(records, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(records)} datasets)", file=sys.stderr)


if __name__ == "__main__":
    main()
