"""Run extraction with a configured model command and record outcomes locally."""

import argparse
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

from .extraction import PROMPT, RAW, read_rows, validate


def fingerprint(*parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode("utf-8")).hexdigest()



@contextmanager
def lock_log(path):
    """Hold an OS lock while reading checkpoints and appending batch results."""
    with path.with_suffix(path.suffix + ".lock").open("a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="model and version label for the run")
    parser.add_argument("--input-per-million", type=float)
    parser.add_argument("--output-per-million", type=float)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--prompt", type=Path, default=PROMPT)
    parser.add_argument("--corpus", type=Path, default=RAW / "deduplicated.jsonl")
    parser.add_argument("--log", type=Path, default=RAW / "batch-extractions.jsonl")
    parser.add_argument("--retry-failures", action="store_true")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("Supply a model runner command after --")
    rates = (args.input_per_million, args.output_per_million)
    if args.jobs < 1 or args.timeout < 1 or any(rate is not None and rate < 0 for rate in rates):
        parser.error("Jobs and timeout must be positive and rates must be nonnegative")
    prompt = args.prompt.read_text(encoding="utf-8")
    reports = read_rows(args.corpus)
    path = args.log
    with lock_log(path):
        return run(args, command, rates, prompt, reports, path)


def run(args, command, rates, prompt, reports, path):
    previous = read_rows(path) if path.exists() else []
    done = {row["run_key"] for row in previous if row["status"] == "ok" or not args.retry_failures}
    def extract(report):
        url, text = report["source_url"], report["text"]
        key = fingerprint(args.model, prompt, url, text)
        if key in done:
            return {"status": "skipped"}
        row = {
            "run_key": key, "source_url": url, "model": args.model,
            "prompt_id": fingerprint(prompt), "started_at": datetime.now(timezone.utc).isoformat(),
            "input_tokens": None, "output_tokens": None, "cost_usd": None,
        }
        start = time.monotonic()
        try:
            result = subprocess.run(
                command, input=json.dumps({"prompt": prompt, "text": text}, ensure_ascii=False),
                encoding="utf-8", capture_output=True, check=True, timeout=args.timeout,
            )
            payload = json.loads(result.stdout)
            usage = payload.get("usage") or {}
            tokens = tuple(usage.get(field) for field in ("input_tokens", "output_tokens"))
            if all(type(count) is int and count >= 0 for count in tokens):
                row["input_tokens"], row["output_tokens"] = tokens
                if None not in rates:
                    row["cost_usd"] = sum(t * p for t, p in zip(tokens, rates)) / 1_000_000
            row["draft"] = payload["response"]
            row["fields"] = validate(row["draft"], text)
            row["status"] = "ok"
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, AttributeError) as error:
            # Exception messages and stderr may contain credentials or source text.
            row.update(status="failed", failure=type(error).__name__)
        row["elapsed_seconds"] = round(time.monotonic() - start, 3)
        return row

    counts = {"ok": 0, "failed": 0, "skipped": 0}
    with path.open("a", encoding="utf-8") as log, ThreadPoolExecutor(max_workers=args.jobs) as workers:
        for row in workers.map(extract, reports):
            counts[row["status"]] += 1
            if row["status"] == "skipped":
                continue
            log.write(json.dumps(row, ensure_ascii=False) + "\n")
            log.flush()
    print(counts)
    return int(counts["failed"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
