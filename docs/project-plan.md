# IncidentMatch: Project Plan Blueprint

Prepared 16 December 2026 · Planning assumptions: 1 person, 8 weeks at about 30 hours a week (240 hours), one rented or free-tier GPU. All counts and targets below are planning goals, not measured results.

## 1. Positioning and contribution

The abstract says existing work gives little support for cross-provider matching. Recent work narrows that gap, so the claim needs to be specific.

| Prior work                                           | What it covers                                                                                                                       | What IncidentMatch adds                                                         |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------- |
| [Chu et al., 2026](https://arxiv.org/abs/2603.16818) | LLM extraction from more than 3,000 AWS, Azure and GCP incident reports, with annotated subsets and open code                        | Recurrence taxonomy, similarity retrieval, cited fix suggestions                |
| [CloudIR-Bench](https://arxiv.org/pdf/2610.29185)    | 950 reports from five systems; LLM root cause and mitigation prediction, including in-context examples picked by semantic similarity | Fine-tuned retriever, failure class labels, time-based split, citation checking |
| Ahmed et al., ICSE 2023                              | Root cause and mitigation recommendation on private Microsoft incidents                                                              | Public data and reproducibility                                                 |

**Revised contribution statement:** a public, taxonomy-labeled, cross-provider incident corpus; a retriever tuned to match symptoms to root-cause patterns; and a temporally honest evaluation of cited remediation suggestions.

Avoid claiming "first public incident dataset". Run a two-day literature check before the proposal is submitted.

## 2. Research questions and success criteria

| ID  | Question                                                                          | Metric                                                    | Target                                                                        |
| --- | --------------------------------------------------------------------------------- | --------------------------------------------------------- | ----------------------------------------------------------------------------- |
| RQ1 | Does fine-tuning improve retrieval of similar past incidents from symptoms alone? | Recall@5, MRR                                             | Higher Recall@5 than the best off-the-shelf model, with a confidence interval |
| RQ2 | Can the failure class be predicted at incident onset?                             | Macro-F1                                                  | 0.50 or higher, above zero-shot LLM                                           |
| RQ3 | Does retrieval improve fix suggestions over a zero-shot LLM?                      | Human rating (1–5), citation precision                    | +0.5 rating points; citation precision 0.85 or higher                         |
| RQ4 | Does matching work across providers?                                              | Recall@5 with the query's provider removed from the index | Report the drop against the full index                                        |

A negative result is still reportable if the protocol is sound.

**Definition of recurrence:** a new incident recurs a past one when both share a failure class and a causal mechanism. The system recognizes recurrence; it does not forecast when an outage will happen.

## 3. Scope

- **In scope:** English public postmortems and detailed status-page reports; text only; advisory suggestions; a simple Streamlit demo.
- **Out of scope:** logs, metrics and traces; automatic remediation; private data; security forensics; reranker; React front end; paper submission.
- **Stretch goal (only if week 6 ends on time):** a "no similar incident" threshold.

## 4. Architecture

flowchart TD  
A\[Public sources\] --> B\[Collect and archive raw pages\]  
B --> C\[Clean and deduplicate\]  
C --> D\[LLM field extraction and human review\]  
D --> E\[(Knowledge base)\]  
E --> F\[BM25 index\]  
E --> G\[Vector index\]  
H\[Live incident description\] --> I\[Hybrid retrieval\]  
F --> I  
G --> I  
I --> J\[Failure class prediction\]  
I --> K\[Grounded generation\]  
K --> L\[Citation check\]  
J --> M\[Web UI\]  
L --> M

| Layer          | Choice                                                                             | Reason                                       |
| -------------- | ---------------------------------------------------------------------------------- | -------------------------------------------- |
| Collection     | Python, httpx, BeautifulSoup                                                       | Add Playwright only if a key source needs it |
| Storage        | JSONL files or SQLite                                                              | No database server to run                    |
| Lexical search | rank_bm25                                                                          | The BM25 baseline                            |
| Vector search  | FAISS or NumPy                                                                     | Enough for a few hundred records             |
| Embeddings     | Sentence-Transformers; compare all-mpnet-base-v2 and BGE-base, tune the better one | Fits one GPU                                 |
| Generation     | One instruct model, hosted API or open-weight                                      | Least setup                                  |
| UI             | Streamlit                                                                          | One file, quick to demonstrate               |
| Tracking       | Git and a results spreadsheet                                                      | Low overhead                                 |

## 5. Data plan

### 5.1 Sources

- AWS Post-Event Summaries (few in number, very detailed).
- Google Cloud and Google Workspace status histories.
- Azure status history and post-incident reviews.
- GitHub, Atlassian, Cloudflare and other engineering blogs or status histories.
- Discovery indexes: danluu/post-mortems on GitHub and the Verica Open Incident Database (check current availability in week 1).
- Existing releases from the two 2026 papers above, after checking their licences. Keep their reports out of your test set if you tune on anything derived from them.

**Volume goals:** 800 raw reports, 500 usable (with a stated cause and fix), 300 human-labeled. Start with three or four providers that are easiest to collect. If the end of week 2 shows fewer than 350 usable, add one provider and label 200.

### 5.2 Record schema

| Field                                           | Notes                                                     |
| ----------------------------------------------- | --------------------------------------------------------- |
| incident_id, source_url, provider, retrieved_at | Provenance                                                |
| start_time, published_at                        | published_at drives the time split                        |
| services, severity, duration                    | Where stated                                              |
| symptoms                                        | Only what was observable at onset. This is the query text |
| trigger                                         | Immediate event                                           |
| root_cause                                      | Underlying mechanism                                      |
| mitigation, long_term_fix                       | Kept separate                                             |
| primary_class, secondary_classes                | From the taxonomy                                         |
| evidence_spans                                  | Character offsets supporting each extracted field         |

**Leakage rule:** strip cause and fix wording from symptoms. Manually audit at least 100 records for leaks.

### 5.3 Cleaning and legal

- Merge repeated updates of one incident; detect near-duplicates across pages before splitting.
- Respect robots rules and site terms, and rate-limit requests.
- Public access does not grant redistribution rights. Release URLs, labels, offsets and collection scripts; include full text only where the licence allows it.
- Remove names and personal handles.

## 6. Taxonomy and annotation

| Code | Class                                | Includes                                                  |
| ---- | ------------------------------------ | --------------------------------------------------------- |
| C1   | Credential or certificate expiry     | Expired certificates, tokens, keys                        |
| C2   | Configuration change                 | Faulty config or flag push                                |
| C3   | Software or automation defect        | Release regression, latent bug, automation acting wrongly |
| C4   | Capacity or traffic overload         | Resource or quota exhaustion, surges, retry storms        |
| C5   | Dependency failure                   | Upstream service unavailable                              |
| C6   | Network and DNS                      | Routing, resolution, load balancer faults                 |
| C7   | Data layer                           | Database failover, corruption, replication lag            |
| C8   | Hardware, power, cooling             | Physical failures                                         |
| C9   | Security event or protective control | Attacks, over-aggressive blocking                         |
| C10  | Other or undetermined                | Insufficient information                                  |

**Tie-break rule:** the primary class is the earliest cause that, if removed, would have prevented the incident. A bad config that exhausts memory is C2 primary, C4 secondary.

**Process**

1. Pilot 30 reports and fix the guideline.
2. Label 300 reports, writing the label before viewing any model suggestion.
3. Ask a second person to label 50 of them and report Cohen's kappa (goal 0.70).
4. If nobody can, relabel 50 yourself two weeks later and report it as self-consistency, a stated limitation.
5. Recheck every test-set label once.

An LLM may pre-fill extracted fields. It should not set gold class labels, and annotators should label before seeing any model suggestion.

## 7. Modeling

### 7.1 Split

Split the 300 labeled reports by date into about 180 train, 50 validation and 70 test (the newest), then freeze. The index for a query contains only incidents published before that query's start time.

This also matters for the LLM baseline, which may have seen older reports in pretraining. Record each model's training cutoff and report results separately for incidents after it.

### 7.2 Retrieval

- Query is the symptoms text. Indexed document is symptoms, trigger and root cause.
- Positive pairs: same class and mechanism in the gold training set, plus LLM-labeled pairs from unlabeled training-period reports.
- Hard negatives: similar symptoms or service, different root cause.
- Loss: MultipleNegativesRankingLoss, 3 epochs, learning rate 2e-5, batch 32, early stopping on validation MRR.
- Hybrid: combine BM25 and vector ranks with reciprocal rank fusion.

### 7.3 Relevance judgments

Class match alone is too coarse to score retrieval. For 40 test queries, pool the top 5 results from every system, hide which system returned each, and grade 0 (unrelated), 1 (same class) or 2 (same mechanism). Recall@k counts grade 2, over queries that have at least one.

### 7.4 Classification

Compare TF-IDF with logistic regression, a linear head on the tuned embeddings, and a zero-shot LLM. All receive symptoms only.

### 7.5 Fix suggestion

1. Retrieve the top 5 incidents.
2. Prompt the model to propose ordered checks and fixes, each tagged with an incident ID.
3. Verify that each cited ID was retrieved and that the cited passage supports the step (entailment model plus manual audit).
4. Drop unsupported steps. If similarity falls below a validation-tuned threshold, answer that no close precedent was found.
5. Label risky actions (restart, rollback, delete) as requiring engineer confirmation.

Treat retrieved text as data in the prompt, never as instructions.

## 8. Evaluation

| Experiment     | Systems compared                                         |
| -------------- | -------------------------------------------------------- |
| Retrieval      | BM25; off-the-shelf embeddings; tuned embeddings; hybrid |
| Classification | The three models in 7.4                                  |
| Generation     | Zero-shot LLM; RAG with BM25; RAG with tuned retriever   |
| Cross-provider | Full index against index without the query's provider    |

- Report bootstrap 95% confidence intervals. With about 70 test incidents, expect them to be wide and say so.
- Report per-class F1 and flag classes with fewer than 5 test examples.
- Human rating: 25 test incidents, 3 systems, blinded; you plus one other rater. Score correctness, actionability and safety from 1 to 5.
- Do an error analysis on 15 failures.
- Do not rely on BLEU or ROUGE as evidence of correct fixes.

## 9. Prototype

**Screen:** one Streamlit page. Paste an incident description; see the predicted class, the top 5 similar incidents with source links, and suggested steps with citations.

**API:** POST /search, POST /classify, POST /suggest, GET /incidents/{id}, POST /feedback.

**Performance goals:** retrieval under 1 second, full answer under 20 seconds, Docker Compose setup on a clean machine.

incidentmatch/  
data/ (raw, processed, splits; tracked with DVC)  
collectors/ extraction/ annotation/  
models/ (retrieval, classifier, rag)  
eval/ api/ web/ tests/ docs/

## 10. Schedule and gates

| Week | Work                                                                 | Exit gate                              | Hours |
| ---- | -------------------------------------------------------------------- | -------------------------------------- | ----- |
| 1    | Read prior work, check sources and licences, schema, first collector | 20 records filled by hand              | 30    |
| 2    | Collectors, cleaning, deduplication, LLM extraction, leak audit      | 350 or more usable records             | 35    |
| 3    | Taxonomy pilot, label 150                                            | Guideline frozen                       | 30    |
| 4    | Label 150 more, freeze split, BM25 and embedding baselines           | Baseline table on validation           | 35    |
| 5    | Fine-tuning, hybrid retrieval, classifier                            | Models chosen on validation            | 30    |
| 6    | RAG, citation check, Streamlit demo                                  | End-to-end demo; code freeze on models | 30    |
| 7    | Final test run, relevance grading, human rating                      | Results frozen                         | 30    |
| 8    | Report, dataset release, demo video                                  | Submission                             | 20    |

Start writing the related work and method sections in weeks 1–6. Tune nothing on test data after week 6.

## 11. If you fall behind

| Cut in this order              | What you keep                               |
| ------------------------------ | ------------------------------------------- |
| 1\. Cross-provider experiment  | RQ1–RQ3                                     |
| 2\. LLM-labeled training pairs | Fine-tuning on gold pairs                   |
| 3\. Streamlit polish           | A working command-line or notebook demo     |
| 4\. Labels beyond 200          | Time-split evaluation, with wider intervals |

Labeling 300 reports at about 10 minutes each is about 50 hours. Time the first 30 and adjust the target.

## 12. Risks

| Risk                                       | Likelihood | Response                                     |
| ------------------------------------------ | ---------- | -------------------------------------------- |
| Collection takes longer than a week or two | High       | Drop hard-to-scrape providers                |
| Single annotator bias                      | High       | Second rater on 50; publish the guideline    |
| Small, imbalanced test set                 | High       | Confidence intervals and per-class counts    |
| Fine-tuning gives no gain                  | Medium     | Report it; keep the hybrid result            |
| Leakage inflates scores                    | Medium     | Onset-only queries, time split, manual audit |
| Unsupported or unsafe suggestions          | Medium     | Citation check, advisory-only interface      |
| Licence restrictions                       | Medium     | Release pointers and labels only             |

## 13. Deliverables

- Labeled dataset with a short datasheet and the annotation guideline.
- Tuned embedding model.
- Reproducible evaluation code.
- Streamlit prototype.
- Final report.

## 14. First week

1. Read the two 2026 papers and inspect their released data; reuse what the licences allow.
2. Fill the schema by hand for 20 reports from at least three providers.
3. Draft guideline version 0.1 from those 20.
4. Record each source's terms in a table.
5. Line up a second rater for weeks 3 and 7.