# Prior work notes (16 December 2026)

Based on a targeted read of both papers and their GitHub repositories, not a full read.

## Chu et al., 2026 (arXiv:2603.16818)

- Task: LLM extraction of fields from incident reports (AWS, Azure, GCP).
- Data: 3,087 reports, 460 labeled, 2016-2024. Repo has raw, cleaned and labeled files.
- Licence: repo is CC0 1.0; paper is CC BY 4.0. The README also links Zenodo record 14010282 (not checked).
- Split: the study compares prompts on labeled samples; I saw no time-based split.
- Future work includes predicting root causes, fine-tuning and RAG.

## CloudIR-Bench (arXiv:2610.29185)

- Task: predict root cause and mitigation from the report title and summary.
- Data: 950 reports (Atlassian 429, Google Cloud 176, GitHub 144, Azure 120, Google Workspace 81).
- Latest incident start in the released files: April 2025.
- Licence: repo is CC BY 4.0. It includes crawlers for Atlassian, Azure, GitHub and Google.
- Split: 70% example pool, 30% evaluation; the paper does not say it is by date.
- Retrieval: top 5 examples by semantic similarity. I saw no retriever fine-tuning or citation check.
- Leakage risk: a keyword search finds cause wording in some summaries (about 40). Not manually verified.
- Future work includes fine-tuning and retrieval-augmented generation, so this gap may close soon.

## What this means for the plan

- Reuse the CloudIR-Bench crawlers and records to save collection time.
- Draw the test set from incidents after April 2025 to avoid overlap with CloudIR-Bench.
- Strip cause wording from any reused summary before using it as a query.
- Do not claim the first public dataset or benchmark.

## My project differs because

it fine-tunes a retriever to match onset-only symptoms to past root causes, tests it on later incidents than those it learned from, and checks that each suggested fix is supported by the incident it cites.
