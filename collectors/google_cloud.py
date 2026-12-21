"""Archive public Google Cloud Service Health incident pages under data/raw/."""

import argparse
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

if __package__:
    from .common import ROOT, StatusSite, save_raw
else:
    from common import ROOT, StatusSite, save_raw


ORIGIN = "https://status.cloud.google.com"
HISTORY = "/products/L3ggmi3Jy4xJmgodFA9K/history"  # Google Compute Engine
INCIDENT_PATH = re.compile(r"/incidents/([A-Za-z0-9]+)")
RAW_DIR = ROOT / "data" / "raw" / "google-cloud"


class HistoryLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = {}

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag != "a" or not href:
            return
        target = urlsplit(urljoin(ORIGIN + HISTORY, href))
        if (target.scheme, target.netloc) == ("https", "status.cloud.google.com"):
            match = INCIDENT_PATH.fullmatch(target.path)
            if match:
                self.ids[match[1]] = None


def collect(limit, delay, incident_ids):
    site = StatusSite(ORIGIN, delay)
    if not incident_ids:
        history = HistoryLinks()
        history.feed(site.page(HISTORY).decode("utf-8"))
        print(f"Compute Engine history lists {len(history.ids)} distinct incidents", flush=True)
        incident_ids = list(history.ids)[:limit]
        if len(incident_ids) < limit:
            raise ValueError(f"Product history exposed only {len(incident_ids)} incident pages")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for incident_id in incident_ids:
        html = site.page(f"/incidents/{incident_id}")
        if b'class="description"' not in html:
            raise ValueError(f"Missing incident update table for {incident_id}")
        target = RAW_DIR / f"{incident_id}.html"
        save_raw(target, html)
        print(f"Saved {target.relative_to(ROOT)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=20, help="pages from Compute Engine history")
    parser.add_argument("--delay", type=int, default=2, help="minimum seconds between requests")
    parser.add_argument("incident_ids", nargs="*", help="fetch these incident IDs instead of history")
    args = parser.parse_args()
    if args.limit < 1 or args.delay < 2:
        parser.error("--limit must be positive and --delay must be at least 2")
    if any(not INCIDENT_PATH.fullmatch(f"/incidents/{value}") for value in args.incident_ids):
        parser.error("incident IDs must be ASCII alphanumeric")
    try:
        collect(args.limit, args.delay, list(dict.fromkeys(args.incident_ids)))
    except (OSError, ValueError) as error:
        print(f"Collection stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
