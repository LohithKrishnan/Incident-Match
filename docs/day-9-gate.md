# Week 2 gate check

The final Day 9 collection snapshot combined 164 first-party report pages, 126 publisher-verified CloudIR-Bench reports, and 34 dated Google Cloud records screened from the Chu et al. reserve. Canonical URLs, shared postmortems, and explicit follow-up links reduced the 324 input rows to 250 incident groups. The remaining near-duplicate candidates stay in the local review ledger. A near-duplicate flag alone does not merge reports with different impact windows.

| Pool | Unique groups | Verified stated cause and concrete fix |
| --- | ---: | ---: |
| CloudIR-Bench training side | 124 | 124 |
| Chu reserve, additional training side | 5 | 5 |
| First-party reports dated through April 2025 | 22 | Not counted in this lower bound |
| First-party reports after April 2025 | 99 | 49 |
| **Total** | **250** | **178** |

The verified lower bound is 172 below the 350-report target. Even at 100% eligibility, the current 250 groups leave a 100-report inventory gap. The 49 reviewed recent groups are potential holdout candidates. Final human labels, benchmark-overlap screening and the chronological freeze remain pending. The two-report margin over the target of about 47 can disappear during those checks.

## Gap work and decisions

- The Chu reserve screen read the archived publisher update timestamps, required a public incident ID, and matched cause and remediation sections. Of 34 screened records, 29 overlapped the intake and five added unique groups. The five were checked against the archived report for a stated cause and concrete action. All five are training-side only.
- Google Cloud product histories and the Confluence and Trello public Atom feeds supplied additional current first-party pages. Eleven additional groups passed the publication, cause and action screen. Google Cloud IDs are mSFVt6PiP557bjRyYsut, 3BvH3LVGcupoYqV6F4Nw, T8gmtofFSTGT5tbhyciF and 41E5S3mkTGDfkZuJZH5k. Atlassian IDs are 6v0066q7rdjx, 7sp5kn3m9vmq, b5skqhpbz9b8, h11gfkgvjhhk, hlvn1w1s45xl, mdwnkr5ct66x and z4jbxrgm72z6.
- Reviewed duplicate pairs included the two July 2022 Google networking reports, the November 2022 Google Storage and BigQuery reports, two mirrored Jira posts about December 2026 user suggestions, and two Confluence pages sharing the same June 2026 postmortem. The corpus keeps all URLs and uses the later source publication timestamp.
- Apply the first two section 11 cuts. Drop the cross-provider experiment and omit LLM-labeled training pairs. Preserve RQ1–RQ3, the chronological split, and a cap of 200 human-validated labels. Do not extend Week 2 to chase the missed 350 gate. Use the remaining week time for source review and human verification, with a CLI or notebook demo if frontend polish falls behind.

The extraction evaluation uses the earlier frozen 218-group corpus. Later intake and reviewed merges are reported separately. No benchmark-derived record is eligible for the test split.

## Leak review

The frozen 100-record sample was reviewed in two batches of 50. The first 50 contained no scorable symptoms. The second 50 contained one source-supported onset symptom without cause or fix wording. Placeholder values, missing responses and unsupported fragments were recorded as unscorable.

| Provider | Sampled | Scorable symptoms | Observed leaks | Unscorable |
| --- | ---: | ---: | ---: | ---: |
| Google Cloud | 74 | 1 | 0 | 73 |
| Atlassian | 19 | 0 | 0 | 19 |
| GitHub | 7 | 0 | 0 | 7 |
| **Total** | **100** | **1** | **0** | **99** |

The leak requirement remains open. One scorable symptom cannot establish a rate near the 5% threshold. The revised prompt failed its development smoke test, and a replacement audit on 100 fresh groups is still unavailable. The final corpus has 86 eligible unseen groups after the review exclusions. Collect or clear at least 14 additional fresh groups and use a stronger extractor before drawing that sample. Keep the Day 6 development result separate. [Day 8 extraction results](day-8-extraction.md)
