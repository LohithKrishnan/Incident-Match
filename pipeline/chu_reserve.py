"""Screen dated Google Cloud updates from the Chu et al. reserve."""

from collections import Counter
from datetime import datetime, timezone
import re

from collectors.normalize import RAW, normalize_report
from .extraction import write_rows

DATASET = "Chu et al. incident extraction"
HEADING = re.compile(r"^\s*[#* ]*(root cause|remediation and prevention|mitigation and prevention)\s*[:* ]*\s*$", re.I | re.M)
ACTION = re.compile(r"\b(?:rolled back|reverted|disabled|rerouted|diverted|restarted|failed over|drained|removed|increased|scaled|added|deployed|throttled|reconfigured|restored|isolated)\b", re.I)


def has_cause_and_action(text):
    matches = list(HEADING.finditer(text))
    sections = {
        match[1].lower(): text[match.end(): matches[i + 1].start() if i + 1 < len(matches) else len(text)].strip()
        for i, match in enumerate(matches)
    }
    fix = sections.get("remediation and prevention", sections.get("mitigation and prevention", ""))
    return len(sections.get("root cause", "").split()) >= 18 and bool(ACTION.search(fix))


def main():
    import duckdb

    rows = duckdb.read_parquet(str(RAW / "chu-gcp.parquet")).project('id, public, updates').fetchall()
    accepted, statuses = [], Counter()
    for incident_id, public, updates in rows:
        if not incident_id or not re.fullmatch(r"[A-Za-z0-9]+", incident_id) or public is False:
            statuses["public_publisher_id_missing"] += 1
            continue
        dated = []
        for update in updates or []:
            text = (update.get("text") or "").strip()
            stamp = update.get("modified") or update.get("created")
            if not text or not stamp:
                continue
            date = datetime.fromisoformat(stamp)
            if date.tzinfo is not None:
                dated.append((date, text))
        if not dated or max(date for date, _ in dated) >= datetime(2025, 5, 1, tzinfo=timezone.utc):
            statuses["pre_cutoff_publication_unverified"] += 1
            continue
        if not any(has_cause_and_action(text) for _, text in dated):
            statuses["cause_and_action_need_review"] += 1
            continue
        dated.sort(key=lambda item: item[0], reverse=True)
        report = normalize_report("google-cloud", incident_id, [date for date, _ in dated],
                                  "\n\n".join(dict.fromkeys(text for _, text in dated)), DATASET)
        accepted.append({**report, "source_dataset_id": incident_id})
        statuses["dated_report_with_cause_section_and_action"] += 1
    write_rows(RAW / "chu-normalized.jsonl", accepted)
    print(dict(statuses))


if __name__ == "__main__":
    main()
