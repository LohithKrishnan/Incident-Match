"""Freeze unseen accuracy and leak review queues from validated batch output."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import random

from collectors.common import ROOT
from .batch import fingerprint
from .extraction import FIELDS, PROMPT, RAW, read_rows, write_rows


def stratified(rows, count, rng):
    groups = defaultdict(list)
    for row in rows:
        groups[row["provider"]].append(row)
    for group in groups.values():
        rng.shuffle(group)
    sampled = Counter()
    initial = {name: len(group) for name, group in groups.items()}
    output = []
    for _ in range(count):
        name = max((name for name in sorted(groups) if groups[name]),
                   key=lambda name: (sampled[name] == 0, initial[name] / (sampled[name] + 1)))
        output.append(groups[name].pop())
        sampled[name] += 1
    rng.shuffle(output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model")
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--prompt", type=Path, default=PROMPT)
    parser.add_argument("--summarize", action="store_true")
    args = parser.parse_args()
    leak_path = RAW / f"leak-review-{args.seed}.jsonl"
    accuracy_path = RAW / f"accuracy-review-{args.seed}.jsonl"
    if args.summarize:
        leaks = defaultdict(Counter)
        for row in read_rows(leak_path):
            counts = leaks[row["provider"]]
            counts["sampled"] += 1
            if row["leaks"] is True:
                counts["leaks"] += 1
                counts["scorable"] += 1
            elif row["leaks"] is False:
                counts["scorable"] += 1
            elif row.get("outcome") == "unscorable":
                counts["unscorable"] += 1
            else:
                counts["pending"] += 1
        accuracy = read_rows(accuracy_path)
        print("Leak counts:", {p: dict(v) for p, v in leaks.items()})
        print("Field error counts (errors, reviewed):", {
            field: (sum(row["errors"][field] is True for row in accuracy),
                    sum(type(row["errors"][field]) is bool for row in accuracy))
            for field in FIELDS
        })
        return
    if not args.model:
        parser.error("--model is required to draw review queues")
    if leak_path.exists() or accuracy_path.exists():
        parser.error("Queues already exist for this seed")
    prompt = args.prompt.read_text(encoding="utf-8")
    pilot = {row["source_url"] for row in read_rows(ROOT / "data" / "hand" / "records.jsonl")}
    previously_reviewed = {url for pattern in ("leak-review-*.jsonl", "accuracy-review-*.jsonl")
                           for path in RAW.glob(pattern) for row in read_rows(path)
                           for url in row["source_urls"]}
    flagged = {row[side] for row in read_rows(RAW / "near-duplicates.jsonl")
               for side in ("left", "right")}
    eligible = []
    for report in read_rows(RAW / "deduplicated.jsonl"):
        if set(report["source_urls"]) & (pilot | previously_reviewed | flagged):
            continue
        key = fingerprint(args.model, prompt, report["source_url"], report["text"])
        eligible.append({
            "provider": report["provider"], "source_url": report["source_url"],
            "source_urls": report["source_urls"], "run_key": key,
        })
    if len(eligible) < 100:
        parser.error(f"Need 100 unseen reports for the leak audit; have {len(eligible)}")
    rng = random.Random(args.seed)
    leaks = stratified(eligible, 100, rng)
    reserved = {row["run_key"] for row in leaks}
    remainder = [r for r in eligible if r["run_key"] not in reserved]
    accuracy = stratified(remainder if len(remainder) >= 30 else eligible, 30, rng)
    write_rows(leak_path, [{**row, "leaks": None, "outcome": "pending", "notes": ""} for row in leaks])
    write_rows(accuracy_path, [{**row, "errors": dict.fromkeys(FIELDS), "notes": ""} for row in accuracy])
    print("Leak queue:", dict(Counter(row["provider"] for row in leaks)))
    print("Accuracy queue:", dict(Counter(row["provider"] for row in accuracy)))


if __name__ == "__main__":
    main()
