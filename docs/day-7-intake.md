# Day 7 verified intake

The CloudIR-Bench intake ledger covered all **479** priority leads. Publisher HTML went through the same normalizer used for first-party snapshots. A release entry passed the conservative verification when the publisher page carried a dated report and the released cause and a fix could both be located in that report. Exact text matching can miss a valid paraphrase. Those leads remain in the review ledger.

| Disposition | Google Cloud | Atlassian | Total |
| --- | ---: | ---: | ---: |
| Pre-cutoff publisher date and cause/fix verified | 126 | 0 | 126 |
| Cause text needs source review | 18 | 2 | 20 |
| Fix text needs source review | 7 | 0 | 7 |
| Publisher URL unresolved in the release | 0 | 326 | 326 |
| **Total** | **151** | **328** | **479** |

The two Atlassian leads with publisher URLs had dated pages. Their released cause text did not pass the exact evidence match. The released Atlassian file contains incident IDs without per-product hosts for the remaining 326 leads. Dates inside status updates establish when those updates were posted. They do not establish when the later cause and fix were published. The rejected or unresolved rows are excluded from the count. Exact disposition by ID is in the ignored `data/raw/reuse-review.jsonl` ledger.

Seven CloudIR-Bench publisher URLs already existed in the 67 Day 6 incident groups. Intake therefore added **119 new training-side groups** from that release. Merged groups retain `source_dataset` and all known source attributions. Every CloudIR-Bench group stays off the test side. [Attribution and licence](data-attribution.md)

The first-party expansion archived 25 Jira and 25 Jira Service Management pages. Cross-product mirrors were grouped with same-incident pages, preserving the latest publication date and all URLs. Before adding the Chu reserve, the combined corpus held **213 unique groups**. It included **76 post-April-2025 first-party groups**, of which **38** were reviewed and have both a stated cause and an actionable fix. The totals support a conservative Day 7 lower bound of **164 usable groups** across the two pools. The recent reviewed pool is **9 short of the 47-report target** before human labeling and split checks.

## Reviewed recent report IDs

| Provider | Verified cause and action |
| --- | --- |
| Google Cloud | 8cY8jdUpEGGbsSMSQk7J, J5ia5t9p3g9Q5Wi7r8Ev, SXRPpPwx2RZ5VHjTwFLx, Xs2XTHzAVC9YnafnPyzj, ow5i3PPK96RduMcb1SsW, utF3FMFdQfwBzJcGG6vf |
| GitHub | 07jlls0lbzmr, 0fj57jwq889s, 121bhnw0ptrb, 3frb6d8ttxj6, 53t083fsgv4t, 6j7gctcffjyj, b88q5hs9vljn, clgx3d626whl, t1q0vzcsl87y, v78mpshn6902, 189rrqcfhc75, 891rm8181xdf, d56dzxzzlw0b, m0wvf9pt3l0l, m0wx9qml7yjh, m310qbkfm3ww, qn8mfv6q5hlx, r2ffm5ty5sfc |
| Atlassian | bvc0xy1vlfgy, fxr44q252yzj, hpkdy4vmq470, j41b2v131b6y, kp6zgtgk83mc, mgg6br7xyc6p, s1l5qlhvlplh, vtywt50wxvtz, 172lcsdmnn5j, 4zrzqs5twmkx, 91wr4x0zhhyj, hnm44n6rz7l7, x40xmc6kx8ft, ws0393rxcgyl |

The two flagged GitHub pairs in this list cover distinct reported November impact windows. Shared overload wording did not justify merging them.
