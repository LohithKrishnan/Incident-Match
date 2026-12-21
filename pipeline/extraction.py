"""Prepare source-only prompt inputs and validate local model responses."""

import argparse
from collections import Counter
import json
from pathlib import Path

from collectors.common import ROOT, save_raw
from .deduplicate import RAW

FIELDS = ("symptoms", "trigger", "root_cause", "mitigation", "long_term_fix")
PROMPT = Path(__file__).with_name("extraction-prompt.md")


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def write_rows(path, rows):
    save_raw(path, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode("utf-8"))


def validate(response, text):
    if set(response) != set(FIELDS):
        raise ValueError("Extraction must contain exactly the five requested fields")
    output, spans = {}, {}
    for field in FIELDS:
        item = response[field]
        if not isinstance(item, dict) or set(item) != {"value", "evidence"}:
            raise ValueError(f"Invalid response shape for {field}")
        value, passages = item["value"], item["evidence"]
        if not isinstance(passages, list):
            raise ValueError(f"Evidence for {field} must be an array")
        if value is None and not passages:
            output[field] = None
            continue
        if not isinstance(value, str) or not value.strip() or not passages:
            raise ValueError(f"Missing value or evidence for {field}")
        output[field] = value.strip()
        spans[field] = []
        for passage in passages:
            if not isinstance(passage, str) or not passage.strip():
                raise ValueError(f"Invalid evidence for {field}")
            start = text.find(passage)
            if start < 0 or text.find(passage, start + 1) >= 0:
                raise ValueError(f"Evidence for {field} must match exactly once")
            spans[field].append({"start": start, "end": start + len(passage)})
    return {**output, "evidence_spans": spans}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "validate"))
    args = parser.parse_args()
    inputs = RAW / "pilot-extraction-inputs.jsonl"
    pilot = read_rows(ROOT / "data" / "hand" / "records.jsonl")
    if args.action == "prepare":
        pages = {url: row["text"] for row in read_rows(RAW / "deduplicated.jsonl")
                 for url in row["source_urls"]}
        prompt = PROMPT.read_text(encoding="utf-8")
        rows = []
        for record in pilot:
            url = record["source_url"]
            if record["provider"] == "Cloudflare":
                text = (RAW / "cloudflare-pilot.txt").read_text(encoding="utf-8")
            else:
                text = pages[url]
            rows.append({"incident_id": record["incident_id"], "prompt": prompt, "text": text})
        write_rows(inputs, rows)
        print(f"Prepared {len(rows)} source-only prompts")
        return
    sources = {r["incident_id"]: r["text"] for r in read_rows(inputs)}
    responses = read_rows(RAW / "pilot-extraction-responses.jsonl")
    ids = [r["incident_id"] for r in responses]
    if len(ids) != len(sources) or set(ids) != set(sources):
        raise ValueError("Expected exactly one response per pilot input")
    rows = [{"incident_id": r["incident_id"], **validate(r["response"], sources[r["incident_id"]])}
            for r in responses]
    reference = {r["incident_id"]: r for r in pilot}
    agreement = Counter(field for row in rows for field in FIELDS
                        if (row[field] is None) == (reference[row["incident_id"]][field] is None))
    write_rows(RAW / "pilot-extraction-validated.jsonl", rows)
    print(f"Validated {len(rows)} responses. Field-presence agreement: {dict(agreement)}")


if __name__ == "__main__":
    main()
