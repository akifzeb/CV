"""Update the peer review count in index.html from the public ORCID record.

Counts every peer review item listed on the ORCID record (public API v3.0)
and writes the exact number into the stats tile and the Peer Review section.
If ORCID cannot be reached or returns something unexpected, the script exits
without touching the file.
"""
import json
import re
import sys
import urllib.request

ORCID = "0000-0003-2188-6704"
URL = f"https://pub.orcid.org/v3.0/{ORCID}/peer-reviews"
PAGE = "index.html"


def fetch():
    req = urllib.request.Request(URL, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def count(data):
    # Reviews are grouped by journal, then by review. Each review item is a
    # peer-review-summary. Count unique put-codes so nothing is double counted.
    codes = set()
    for group in data.get("group", []):
        for sub in group.get("peer-review-group", []):
            for item in sub.get("peer-review-summary", []):
                codes.add(item.get("put-code"))
    return len(codes)


def main():
    try:
        data = fetch()
    except Exception as e:
        print(f"Could not reach ORCID ({e}). No changes made.")
        return 0
    n = count(data)
    if n == 0:
        print("ORCID returned no peer reviews. No changes made.")
        return 0
    print(f"ORCID: {n} peer reviews")

    page = open(PAGE, encoding="utf-8").read()
    new = re.sub(r'(<div class="tile"><b>)[\d,+]+(</b><span>Peer reviews)',
                 rf"\g<1>{n}\2", page)
    new = re.sub(r"<strong>[\d,+]+ peer reviews for",
                 f"<strong>{n} peer reviews for", new)
    if new == page:
        print("Count unchanged. Nothing to commit.")
        return 0
    open(PAGE, "w", encoding="utf-8").write(new)
    print("index.html updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
