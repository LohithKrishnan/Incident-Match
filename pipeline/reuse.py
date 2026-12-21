"""Verify CloudIR-Bench leads against cached publisher reports."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit
from zipfile import ZipFile

from collectors.common import StatusSite, save_raw
from collectors.normalize import RAW, SOURCES, normalize_page
from .extraction import write_rows

DATASET = "CloudIR-Bench"
PROVIDERS = {"google_cloud": "google-cloud", "atlassian": None}
PLACEHOLDERS = {"", "n/a", "na", "none", "unknown", "null", "-", "not available"}
FIX_FIELDS = ("mitigation", "long-term mitigation")


def present(value):
    return isinstance(value, str) and value.strip().casefold() not in PLACEHOLDERS


def leads(archive):
    with ZipFile(archive) as release:
        for provider in PROVIDERS:
            suffix = f"/datasets/CloudIR-Bench/{provider}.json"
            name = next(name for name in release.namelist() if name.endswith(suffix))
            for key, row in json.loads(release.read(name)).items():
                if not re.fullmatch(r"[A-Za-z0-9]+", key):
                    continue
                if present(row.get("root_cause")) and any(present(row.get(k)) for k in FIX_FIELDS):
                    yield provider, key, row


def resolve(provider, key, row, first_party):
    if provider == "google_cloud":
        return "google-cloud"
    known = {origin: source for source, (name, origin) in SOURCES.items() if name == "Atlassian"}
    if key in first_party:
        return first_party[key]
    for value in row.values():
        if not isinstance(value, str):
            continue
        for url in re.findall(r"https://[^\s)\]<>]+", value):
            parts = urlsplit(url)
            if parts.path.rstrip(".,;") == f"/incidents/{key}":
                if source := known.get(f"{parts.scheme}://{parts.netloc}"):
                    return source
    return None


def words(text):
    return " " + " ".join(re.findall(r"\w+", text.casefold())) + " "


def grounded(value, text):
    # Require the complete upstream annotation to occur in the publisher text.
    normalized = words(value)
    return len(normalized.split()) >= 8 and normalized in text


def audit(archive, fetch):
    accepted, ledger = [], []
    sites = {}
    first_party = {path.stem: source for source, (name, _) in SOURCES.items() if name == "Atlassian"
                   for path in (RAW / source).glob("*.html")}
    for provider, key, annotation in leads(archive):
        item = {"dataset_id": key, "dataset_provider": provider}
        source = resolve(provider, key, annotation, first_party)
        if not source:
            ledger.append({**item, "status": "publisher_url_unresolved"})
            continue
        origin = SOURCES[source][1]
        own = RAW / source / f"{key}.html"
        archive_source = "cloudir-google" if source == "google-cloud" else f"cloudir-{source}"
        path = own if own.exists() else RAW / archive_source / f"{key}.html"
        if not path.exists() and fetch:
            if source not in sites:
                sites[source] = StatusSite(origin, 2)
            try:
                html = sites[source].page(f"/incidents/{key}")
            except HTTPError as error:
                if error.code not in (404, 410):
                    raise
                ledger.append({**item, "status": f"publisher_http_{error.code}"})
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            save_raw(path, html)
        if not path.exists():
            ledger.append({**item, "status": "publisher_snapshot_missing"})
            continue
        try:
            normalized = normalize_page(path, source)
        except ValueError:
            normalized = None
        if not normalized:
            ledger.append({**item, "status": "dated_publisher_text_missing"})
            continue
        item["source_url"] = normalized["source_url"]
        item["published_at"] = normalized["published_at"]
        if datetime.fromisoformat(normalized["published_at"]) >= datetime(2025, 5, 1, tzinfo=timezone.utc):
            ledger.append({**item, "status": "reused_version_after_cutoff"})
            continue
        text = words(normalized["text"])
        if not grounded(annotation["root_cause"], text):
            ledger.append({**item, "status": "cause_requires_source_review"})
            continue
        if not any(grounded(annotation.get(k) or "", text) for k in FIX_FIELDS):
            ledger.append({**item, "status": "fix_requires_source_review"})
            continue
        accepted.append({**normalized, "source_dataset": DATASET, "source_dataset_id": key})
        ledger.append({**item, "status": "publisher_date_and_text_match"})
    return accepted, ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=RAW / "cloudir-audit.zip")
    parser.add_argument("--fetch", action="store_true", help="archive missing pages from known publishers")
    args = parser.parse_args()
    records, ledger = audit(args.archive, args.fetch)
    write_rows(RAW / "reused-normalized.jsonl", records)
    write_rows(RAW / "reuse-review.jsonl", ledger)
    print(f"{len(ledger)} leads. {dict(Counter(row['status'] for row in ledger))}")


if __name__ == "__main__":
    main()
