"""Normalize archived incident pages into ignored JSONL for local analysis."""

import argparse
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from .common import ROOT, save_raw
from .google_cloud import ORIGIN as GOOGLE_ORIGIN
from .statuspage import ATOM, SITES, is_maintenance


RAW = ROOT / "data" / "raw"
SOURCES = {"google-cloud": ("Google Cloud", GOOGLE_ORIGIN), **SITES}
GOOGLE_CLOCK = re.compile(r"\d{1,2} \w{3} \d{4} \d\d:\d\d (PST|PDT)")
SEPARATORS = {"br", "p", "div", "li", "h1", "h2", "h3", "h4", "tr", "td"}


class ReportBlocks(HTMLParser):
    def __init__(self, selectors):
        super().__init__()
        self.selectors = selectors
        self.blocks = []
        self.timestamps = []
        self.active = None
        self.depth = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-datetime-unix" in attrs:
            self.timestamps.append(int(attrs["data-datetime-unix"]))
        if self.active:
            if tag == self.active[0]:
                self.depth += 1
            if tag in SEPARATORS:
                self.parts.append(" ")
            return
        for name in (attrs.get("class") or "").split():
            if (tag, name) in self.selectors:
                self.active = (tag, name)
                self.depth = 1
                break

    def handle_endtag(self, tag):
        if not self.active:
            return
        if tag in SEPARATORS:
            self.parts.append(" ")
        if tag == self.active[0]:
            self.depth -= 1
            if self.depth == 0:
                self.blocks.append((self.active[1], " ".join("".join(self.parts).split())))
                self.parts.clear()
                self.active = None

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)


def normalize_page(path: Path, source: str):
    """Return the four collection-stage fields or reject an incomplete snapshot."""
    if source == "google-cloud":
        selectors = {("th", "date"), ("td", "time"), ("td", "description")}
        body_classes = {"description"}
    else:
        selectors = {("div", "update-body"), ("div", "postmortem-body")}
        body_classes = {"update-body", "postmortem-body"}
    report = ReportBlocks(selectors)
    report.feed(path.read_text(encoding="utf-8"))
    report.close()
    dates = []
    if source == "google-cloud":
        day = ""
        for name, value in report.blocks:
            if name == "date":
                day = value
            if name == "time":
                clock = f"{day} {value}"
                if match := GOOGLE_CLOCK.fullmatch(clock):
                    offset = -7 if match[1] == "PDT" else -8
                    dates.append(datetime.strptime(clock[:-4], "%d %b %Y %H:%M")
                                 .replace(tzinfo=timezone(timedelta(hours=offset))))
    else:
        atom_path = path.with_suffix(".atom")
        if atom_path.exists():
            entry = ET.parse(atom_path).getroot()
            if is_maintenance(entry):
                return None
            for field in ("updated", "published"):
                if value := entry.findtext(f"a:{field}", namespaces=ATOM):
                    stamp = datetime.fromisoformat(value)
                    if stamp.tzinfo is None:
                        raise ValueError(f"Missing time zone in {atom_path}")
                    dates.append(stamp)
        dates.extend(datetime.fromtimestamp(ms / 1000, timezone.utc) for ms in report.timestamps)
    text = "\n\n".join(body for name, body in report.blocks if name in body_classes and body)
    try:
        return normalize_report(source, path.stem, dates, text)
    except ValueError as error:
        raise ValueError(f"{error}: {path}") from error


def normalize_report(source, incident_id, dates, text, source_dataset=None):
    provider, origin = SOURCES[source]
    if not dates or not text or any(date.tzinfo is None for date in dates):
        raise ValueError("Incident has no dated report text")
    return {
        "provider": provider,
        "source_url": f"{origin}/incidents/{incident_id}",
        "published_at": max(dates).astimezone(timezone.utc).isoformat(),
        "text": text,
        "source_dataset": source_dataset,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        records = [
            record
            for source in SOURCES
            for path in sorted((RAW / source).glob("*.html"))
            if (record := normalize_page(path, source)) is not None
        ]
        if not records:
            raise ValueError("No incident pages under data/raw/")
        body = "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records)
        output = RAW / "normalized.jsonl"
        save_raw(output, body.encode("utf-8"))
    except (OSError, ValueError, ET.ParseError) as error:
        parser.exit(1, f"Normalization stopped: {error}\n")
    print(f"Normalized {len(records)} incident pages to {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
