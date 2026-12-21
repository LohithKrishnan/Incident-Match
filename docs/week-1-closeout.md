# Week 1 closeout

## Date coverage

Cutoff is 1 May 2025 at 00:00 UTC, following the April 2025 endpoint observed in the CloudIR-Bench release. The count uses the latest dated report text represented by `published_at`. Check incident onset and deduplicate across sources and benchmark releases when constructing the holdout. The held-out test set will use the newest eligible incident labels.

| Source | Saved incident pages normalized | Published after April 2025 | Annotated pilot records after April 2025 |
| --- | ---: | ---: | ---: |
| Google Cloud | 24 | 6 | 4 |
| GitHub | 25 | 25 | 8 |
| Atlassian | 19 | 19 | 3 |
| Cloudflare | 0 | 0 | 1 |
| **Total** | **68** | **50** | **16** |

The 20-record pilot also has 16 post-cutoff records when counted by onset. The four older pilot records are IM-001, IM-002, IM-011 and IM-013. Combining the normalized archive with the pilot yields **51 distinct post-cutoff URLs** before screening for cause and fix, deduplicating incident chains, or checking benchmark overlap. All 16 post-cutoff pilot records still require human validation. The pilot is **54 annotations** below the target of about 70 even before screening. The raw candidate pool is **19 URLs** below 70 at best.

For Week 2, prioritize recent provider postmortems with a dated full report and explicit cause and recovery. Expand collection beyond Compute Engine to other Google Cloud product histories. Review a separately cleared, date-addressable postmortem archive for additional cross-provider coverage. Recount usable and deduplicated post-cutoff candidates before labeling begins. Reserve at least 70 that pass screening for the newest holdout. The [Day 4 yield review](day-4-collection.md) records why the current sources cannot meet the 350-usable target alone.

## Week 1 gate

| Check | Result |
| --- | --- |
| 20 pilot annotations from at least three providers | Pass. The committed dataset holds 20 original incident annotations from four providers, with source URLs and evidence locations. These are assistant-annotated and await human validation. |
| Annotation guideline v0.2 | Pass. It screens for named cause and concrete fix, distinguishes absence of evidence from C10, and incorporates the timing and causal rules from the pilot. |
| Source terms populated | Pass. All 11 rows supply a terms or uncertainty entry and a redistribution assessment. |
| Rater or fallback | Fallback chosen. No candidate response or contact is recorded. Schedule a blind human relabeling of 50 records at least two weeks after the first human pass and report self-consistency. |
| Collectors and normalizer | Pass. Live runs produced saved HTML from Google Cloud, GitHub and Bitbucket. The normalizer produced 68 unique incident rows with text and UTC publication timestamps. It excluded six scheduled maintenance entries from the Bitbucket archive. |
| Related-work draft | Pass. A draft covering incident extraction, CloudIR-Bench and the planned temporal evaluation is in `docs/related-work-draft.md`. |
| Week 2 target readiness | Open. About 114 usable reports are projected from the verified source inventories. Date coverage also falls short of the 70-label holdout target. |

## Hours

| Work | Planned hours | Actual tracking |
| --- | ---: | --- |
| Day 1 setup and prior work | 6 | Unrecorded |
| Day 2 source review and first ten records, including commit and push | 6 | Unrecorded |
| Day 3 second ten records, v0.1 and first collector | 6 | Unrecorded |
| Day 4 collectors, normalization, yield and rater decision | 6 | Completed in the shared Day 4–5 session below |
| Day 5 dates, guideline, related work and closeout | 6 | Completed in the shared Day 4–5 session below |
| **Week 1 budget** | **30** | **Full actual total unavailable** |

The plan allocates 30 hours, including a half-hour allowance for the Day 2 commit and push. The Day 4–5 tool log spans at least four minutes of wall time before the closeout commit. This is a session observation, not a measure of human work hours. Earlier actual hours were not logged, so the variance against the 30-hour budget cannot be determined from the repository.
