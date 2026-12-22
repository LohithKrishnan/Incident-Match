"""Merge incident revisions and flag near-duplicate pages before splitting."""

import argparse
from collections import defaultdict
from datetime import datetime
from itertools import combinations
import json
import re
from urllib.parse import urlsplit, urlunsplit

from collectors.common import ROOT, save_raw

RAW = ROOT / "data" / "raw"
REVIEWED_ALIASES = {
    "https://status.cloud.google.com/incidents/PCibvK1LbstDfPKPGfRC":
        "https://status.cloud.google.com/incidents/vLsxuKoRvykNHW3nnhsJ",
    "https://status.cloud.google.com/incidents/fMoBTKwAsJdvLrxXusAB":
        "https://status.cloud.google.com/incidents/NXMPMbVyi51BMicBX3ga",
    "https://jira-service-management.status.atlassian.com/incidents/3sfsd493j8fd":
        "https://jira-software.status.atlassian.com/incidents/80myqd3ppj1k",
    "https://confluence.status.atlassian.com/incidents/vcf8hmz1l4w2":
        "https://confluence.status.atlassian.com/incidents/6v0066q7rdjx",
}
SUMMARY_LINK = re.compile(r"(?:combined incident summary|combined summary in this related incident)[^\n]{0,160}?(https://[^\s<>]+)", re.I)


def canonical_url(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or not parts.path:
        raise ValueError(f"Invalid incident source URL: {url}")
    return urlunsplit(("https", parts.netloc.lower(), parts.path.rstrip("/"), "", ""))


def merge_revisions(rows):
    revisions = defaultdict(list)
    for row in rows:
        revisions[canonical_url(row["source_url"])].append(row)
    merged = {}
    for url, snapshots in revisions.items():
        ordered = sorted(snapshots, key=lambda row: datetime.fromisoformat(row["published_at"]), reverse=True)
        latest = ordered[0]
        if len({row["provider"] for row in ordered}) != 1:
            raise ValueError(f"Conflicting providers for {url}")
        blocks = dict.fromkeys(block.strip() for row in ordered
                               for block in row["text"].split("\n\n") if block.strip())
        attributions = list(dict.fromkeys(
            (row["source_dataset"], row.get("source_dataset_id"))
            for row in snapshots if row.get("source_dataset")
        ))
        merged[url] = {
            **latest, "source_url": url, "text": "\n\n".join(blocks),
            "source_attributions": attributions,
        }
    return merged


def merge_summary_links(records):
    aliases = mirror_links(records)
    for source, target in REVIEWED_ALIASES.items():
        if source in records and target in records:
            aliases[source] = target
    for url, row in records.items():
        for match in SUMMARY_LINK.finditer(row["text"]):
            target = canonical_url(match[1].rstrip(".,)"))
            if target != url and target in records and records[target]["provider"] == row["provider"]:
                aliases[url] = target
                break
    groups = defaultdict(list)
    for url, row in records.items():
        target = url
        visited = set()
        while target in aliases and target not in visited:
            visited.add(target)
            target = aliases[target]
        if target in visited:
            raise ValueError(f"Cycle in combined-summary links for {url}")
        groups[target].append(row)
    output = []
    for target, group in sorted(groups.items()):
        group.sort(key=lambda row: row["source_url"] != target)
        blocks = dict.fromkeys(block for row in group for block in row["text"].split("\n\n"))
        attributions = list(dict.fromkeys(pair for row in group for pair in row["source_attributions"]))
        dataset, dataset_id = attributions[0] if attributions else (None, None)
        output.append({
            **records[target],
            "published_at": max((r["published_at"] for r in group), key=datetime.fromisoformat),
            "text": "\n\n".join(blocks),
            "source_urls": [row["source_url"] for row in group],
            "source_dataset": dataset,
            "source_dataset_id": dataset_id,
            "source_attributions": attributions,
        })
    return output


def shingles(text):
    words = re.findall(r"\w+", text.casefold())
    return set(zip(words, words[1:], words[2:], words[3:], words[4:]))


def mirror_links(records):
    """Group mirrored reports with substantial matching text and close publication."""
    parents = {}

    def root(url):
        while url in parents:
            url = parents[url]
        return url

    atlassian = [(url, row, shingles(row["text"])) for url, row in records.items()
                 if row["provider"] == "Atlassian"]
    for (left, a, a_words), (right, b, b_words) in combinations(atlassian, 2):
        if urlsplit(left).hostname == urlsplit(right).hostname:
            continue
        if abs((datetime.fromisoformat(a["published_at"]) -
                datetime.fromisoformat(b["published_at"])).total_seconds()) > 14 * 86400:
            continue
        shared = len(a_words & b_words)
        a_blocks = set(a["text"].split("\n\n"))
        b_blocks = set(b["text"].split("\n\n"))
        same_postmortem = any(len(block.split()) >= 120 for block in a_blocks & b_blocks)
        if same_postmortem or (shared >= 45 and
                (shared / len(a_words | b_words) >= 0.85 or min(len(a_words), len(b_words)) == shared)):
            x, y = sorted((root(left), root(right)))
            if x != y:
                parents[y] = x
    return parents


def near_duplicates(records, threshold=0.25):
    signatures = [(record, shingles(record["text"])) for record in records]
    candidates = []
    for (left, a), (right, b) in combinations(signatures, 2):
        shared = len(a & b)
        if shared < 25:
            continue
        score = shared / len(a | b)
        containment = shared / min(len(a), len(b))
        if score >= threshold or containment >= 0.65:
            candidates.append({
                "left": left["source_url"], "right": right["source_url"],
                "jaccard": round(score, 3), "containment": round(containment, 3),
            })
    return candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-reuse", action="store_true")
    parser.add_argument("--include-chu", action="store_true")
    args = parser.parse_args()
    rows = [json.loads(line) for line in (RAW / "normalized.jsonl").read_text(encoding="utf-8").splitlines()]
    if args.include_reuse:
        rows.extend(json.loads(line) for line in (RAW / "reused-normalized.jsonl").read_text(encoding="utf-8").splitlines())
    if args.include_chu:
        rows.extend(json.loads(line) for line in (RAW / "chu-normalized.jsonl").read_text(encoding="utf-8").splitlines())
    records = merge_summary_links(merge_revisions(rows))
    candidates = near_duplicates(records)
    for name, items in (("deduplicated", records), ("near-duplicates", candidates)):
        body = "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in items)
        save_raw(RAW / f"{name}.jsonl", body.encode("utf-8"))
    print(f"{len(rows)} pages -> {len(records)} incident groups, {len(candidates)} pairs for review")


if __name__ == "__main__":
    main()
