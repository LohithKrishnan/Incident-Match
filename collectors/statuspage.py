"""Archive GitHub or Bitbucket incidents discovered through public Atom feeds."""

import argparse
from datetime import datetime
import re
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from .common import ROOT, StatusSite, save_raw


SITES = {
    "github": ("GitHub", "https://www.githubstatus.com"),
    "bitbucket": ("Atlassian", "https://bitbucket.status.atlassian.com"),
    "jira": ("Atlassian", "https://jira-software.status.atlassian.com"),
    "jira-service-management": ("Atlassian", "https://jira-service-management.status.atlassian.com"),
    "confluence": ("Atlassian", "https://confluence.status.atlassian.com"),
    "trello": ("Atlassian", "https://trello.status.atlassian.com"),
}
ATOM = {"a": "http://www.w3.org/2005/Atom"}
INCIDENT = re.compile(r"/incidents/([a-z0-9]+)")


def is_maintenance(entry):
    content = entry.findtext("a:content", default="", namespaces=ATOM)
    return "<strong>Scheduled</strong>" in content


def entries(raw, origin):
    feed = ET.fromstring(raw)
    if feed.tag != f"{{{ATOM['a']}}}feed":
        raise ValueError("Expected an Atom feed")
    for entry in feed.findall("a:entry", ATOM):
        for link in entry.findall("a:link", ATOM):
            if link.get("rel", "alternate") != "alternate":
                continue
            url = urlsplit(link.get("href", ""))
            match = INCIDENT.fullmatch(url.path)
            if f"{url.scheme}://{url.netloc}" == origin and match:
                yield match[1], entry
                break


def collect(source, delay, limit):
    _, origin = SITES[source]
    site = StatusSite(origin, delay)
    feed = site.page("/history.atom", "application/atom+xml")
    incidents = {
        key: entry for key, entry in entries(feed, origin) if not is_maintenance(entry)
    }
    if not incidents:
        raise ValueError("No incident links in feed")
    dates = sorted(
        datetime.fromisoformat(entry.findtext("a:published", namespaces=ATOM)
                               or entry.findtext("a:updated", namespaces=ATOM) or "")
        for entry in incidents.values()
    )
    print(f"{source}: {len(dates)} incidents, {dates[0].date()} to {dates[-1].date()}", flush=True)
    directory = ROOT / "data" / "raw" / source
    directory.mkdir(parents=True, exist_ok=True)
    save_raw(directory / "history.atom", feed)
    for incident_id, entry in list(incidents.items())[:limit]:
        html = site.page(f"/incidents/{incident_id}")
        if b"incident-updates-container" not in html:
            raise ValueError(f"Missing incident content for {incident_id}")
        save_raw(directory / f"{incident_id}.atom", ET.tostring(entry, encoding="utf-8"))
        save_raw(directory / f"{incident_id}.html", html)
        print(f"Saved {incident_id}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=SITES)
    parser.add_argument("--delay", type=int, default=2)
    parser.add_argument("--limit", type=int, help="maximum incident pages, default all in feed")
    args = parser.parse_args()
    if args.delay < 2 or (args.limit is not None and args.limit < 1):
        parser.error("--delay must be at least 2 and --limit must be positive")
    try:
        collect(args.source, args.delay, args.limit)
    except (OSError, ValueError, ET.ParseError) as error:
        print(f"Collection stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
