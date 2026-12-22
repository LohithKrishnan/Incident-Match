# IncidentMatch

Match a new cloud incident's symptoms to past public postmortems and suggest cited, advisory fixes.

Week 1 pilot includes 20 source-annotated incidents from four providers.

- `docs/project-plan.md`: 8-week plan
- `docs/notes.md`: prior work and positioning
- `docs/sources.csv`: data sources and their terms
- `data/hand/records.jsonl`: pilot annotations and evidence offsets
- `docs/annotation-guideline-v0.2.md`: current screening, annotation and evidence instructions
- `docs/guideline-notes.md`: decisions and friction from the pilot
- `docs/related-work-draft.md`: draft comparison with prior work
- `docs/week-1-closeout.md`: date coverage, gate results and budget log
- `docs/week-2-plan.md`: collection decisions and scope cuts
- `docs/day-8-extraction.md`: local extraction and field checks
- `docs/day-9-gate.md`: usable volume and leak-review outcome
- `data/raw/`: local raw pages (ignored by Git)
- `collectors/`, `eval/`: code

## Collect Google Cloud incident pages

Run `python collectors/google_cloud.py --limit 20` from the repository root. The collector checks the live robots policy, follows incident links from the Compute Engine product history and writes HTML to `data/raw/google-cloud/`. It spaces requests by at least two seconds and stops on failed requests or disallowed paths. Pass incident IDs as positional arguments to archive specific reports.

The first run saved 20 pages on 21 December 2026. The 12 June 2025 Service Control, 23 October 2024 cooling and 1 September 2026 network reports were spot-checked against their rendered public pages.

## Collect GitHub and Bitbucket incidents

```powershell
python -m collectors.statuspage github
python -m collectors.statuspage bitbucket
python -m collectors.normalize
```

The Statuspage collectors discover incident links in each public Atom feed and save the feed, per-incident entry and HTML pages under `data/raw/`. Use `--limit 10` for a smaller run. The normalizer reads all three providers' archived HTML and writes provider, source URL, UTC publication timestamp and report text to ignored `data/raw/normalized.jsonl`. It uses the latest dated update included in each snapshot, with the Atom revision time where available. A page without dated report text stops normalization with an error.

See the [Day 4 yield estimate](docs/day-4-collection.md) for the observed archive limits and sample review.

## Run extraction and review locally

The [Day 7 intake](docs/day-7-intake.md) describes verification and attribution for reused records. To rebuild the local pool, normalize the provider archives, run `python -m pipeline.reuse`, then run `python -m pipeline.deduplicate --include-reuse`. The merge keeps both first-party aliases and any upstream dataset provenance.

Point the batch runner at a model command that reads one JSON object from standard input and returns an extraction object under `response`, with optional `usage.input_tokens` and `usage.output_tokens`. For a local llama.cpp server bound to loopback on port 8091, use:

```powershell
python -m pipeline.batch --model MODEL_VERSION --jobs 4 --timeout 180 --input-per-million 0 --output-per-million 0 -- python -m pipeline.local_model
python -m pipeline.review --model MODEL_VERSION --seed 789
python -m pipeline.review --seed 789 --summarize
```

The seed freezes the 100-report provider-stratified leak queue and the 30-report field-review queue before scoring. The batch logs validated spans, failures, reported token usage, and estimated model charges under `data/raw/`. Reviewers should count missing or unusable symptom fields separately from genuine symptom text free of causal wording. To evaluate the revised prompt, pass `--prompt pipeline/extraction-prompt-v2.md` to both extraction and sampling and use a fresh seed with unused incident groups.
