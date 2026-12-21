"""Archive public Google Cloud Service Health incident pages under data/raw/."""

import argparse
import re
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser


ORIGIN = "https://status.cloud.google.com"
HISTORY = "/products/L3ggmi3Jy4xJmgodFA9K/history"  # Google Compute Engine
USER_AGENT = "IncidentMatchCollector/0.1"
INCIDENT_PATH = re.compile(r"/incidents/([A-Za-z0-9]+)")
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "google-cloud"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class StatusSite:
    def __init__(self, delay):
        self.delay = delay
        self.next_request = 0.0
        self.opener = build_opener(NoRedirect())
        self.rules = RobotFileParser(ORIGIN + "/robots.txt")
        raw = self.request("/robots.txt", "text/plain").decode("utf-8-sig")
        directives = [line.partition("#")[0].strip() for line in raw.splitlines()]
        rules = [
            line.partition(":")[2]
            for line in directives
            if line.lower().startswith(("allow:", "disallow:"))
        ]
        if not any(line.lower().startswith("user-agent:") for line in directives):
            raise ValueError("Unrecognized robots.txt response")
        if any("*" in rule or "$" in rule for rule in rules):
            raise ValueError("robots.txt uses patterns this parser cannot safely evaluate")
        self.rules.parse(directives)
        self.delay = max(delay, self.rules.crawl_delay(USER_AGENT) or 0)
        request_rate = self.rules.request_rate(USER_AGENT)
        if request_rate and request_rate.requests:
            self.delay = max(self.delay, request_rate.seconds / request_rate.requests)
        self.next_request = max(self.next_request, time.monotonic() + self.delay)

    def request(self, path, content_type):
        time.sleep(max(0, self.next_request - time.monotonic()))
        request = Request(ORIGIN + path, headers={"User-Agent": USER_AGENT})
        with self.opener.open(request, timeout=30) as response:
            if response.headers.get_content_type() != content_type:
                raise ValueError(f"Unexpected content type for {path}")
            body = response.read()
        self.next_request = time.monotonic() + self.delay
        return body

    def page(self, path):
        if not self.rules.can_fetch(USER_AGENT, ORIGIN + path):
            raise ValueError(f"robots.txt disallows {path}")
        return self.request(path, "text/html")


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
    site = StatusSite(delay)
    if not incident_ids:
        history = HistoryLinks()
        history.feed(site.page(HISTORY).decode("utf-8"))
        incident_ids = list(history.ids)[:limit]
        if len(incident_ids) < limit:
            raise ValueError(f"Product history exposed only {len(incident_ids)} incident pages")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for incident_id in incident_ids:
        html = site.page(f"/incidents/{incident_id}")
        if b'class="description"' not in html:
            raise ValueError(f"Missing incident update table for {incident_id}")
        target = RAW_DIR / f"{incident_id}.html"
        handle = NamedTemporaryFile(dir=RAW_DIR, suffix=".part", delete=False)
        temporary = Path(handle.name)
        try:
            with handle:
                handle.write(html)
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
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
