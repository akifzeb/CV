"""Update the Google Scholar figures in index.html.

Reads citations, h-index and i10-index (All column) from the public Scholar
profile and rewrites the matching stat tiles and the date in the stats note.
Citations are shown rounded down to the nearest 500 with a "+" (3,672 shows
as 3,500+). If Scholar blocks the request or the page layout changes, the
script exits without touching the file.
"""
import datetime
import re
import sys
import urllib.request

USER = "aaiasbUAAAAJ"
URL = f"https://scholar.google.com/citations?user={USER}&hl=en"
PAGE = "index.html"


def fetch():
    req = urllib.request.Request(URL, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def parse(html):
    # The stats table has cells with class gsc_rsb_std, in the order
    # citations(all, since), h-index(all, since), i10(all, since).
    vals = re.findall(r'class="gsc_rsb_std">(\d+)<', html)
    if len(vals) < 6:
        return None
    return int(vals[0]), int(vals[2]), int(vals[4])


def main():
    try:
        html = fetch()
    except Exception as e:
        print(f"Could not reach Google Scholar ({e}). No changes made.")
        return 0
    stats = parse(html)
    if not stats:
        print("Scholar returned a page without the stats table "
              "(probably a CAPTCHA). No changes made.")
        return 0
    cites, h, i10 = stats
    print(f"Scholar: citations={cites} h-index={h} i10-index={i10}")

    shown = f"{(cites // 500) * 500:,}+"
    page = open(PAGE, encoding="utf-8").read()
    new = page
    new = re.sub(r'(<div class="tile"><b>)[^<]*(</b><span>Citations</span>)',
                 rf'\g<1>{shown}\2', new)
    new = re.sub(r'(<div class="tile"><b>)\d+(</b><span>h-index</span>)',
                 rf'\g<1>{h}\2', new)
    new = re.sub(r'(<div class="tile"><b>)\d+(</b><span>i10-index</span>)',
                 rf'\g<1>{i10}\2', new)
    if new == page:
        print("Figures unchanged. Nothing to commit.")
        return 0
    stamp = datetime.date.today().strftime("%b %y")
    new = re.sub(r'Citation metrics from Google Scholar, [A-Za-z]{3} \d{2}\.',
                 f"Citation metrics from Google Scholar, {stamp}.", new)
    open(PAGE, "w", encoding="utf-8").write(new)
    print("index.html updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
