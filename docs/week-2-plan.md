# Week 2 volume decision

## Release audit

| Release | Observed inventory | Cause and fix pre-screen | Publication dates |
| --- | ---: | ---: | --- |
| CloudIR-Bench Atlassian | 429 | 328 | No explicit publication field |
| CloudIR-Bench Google Cloud | 176 | 151 | No explicit publication field |
| CloudIR-Bench other three datasets | 345 | 333 | No explicit publication field |
| Chu et al. cleaned AWS, Azure and GCP | 3,087 | Unverified in report prose | The inspected CSVs lack a structured publication field |
| Chu et al. labeled subset | 460 | Root-cause labels exist. No structured fix label. | Start times are available in labels. They do not establish publication. |

The CloudIR-Bench pre-screen counts non-placeholder root cause plus mitigation or long-term mitigation. It does not establish whether the mechanism or fix is concrete. Across the two priority CloudIR-Bench files, a keyword scan flagged 24 summaries for possible cause or remediation wording. Treat that as a screening signal and rewrite all onset symptoms from dated source evidence. The published decision counts zero new usable reports until their publication dates, evidence and fixes are checked and duplicates are removed.

## Collection order and targets

1. Add Atlassian public product histories beyond Bitbucket, starting with products already represented in CloudIR-Bench. Use the release as a discovery index. Match IDs to the correct product host and verify robots rules and supported paths on each host before collecting. Follow linked incident pages to recover postmortems and their publication times. Review a sample from each product before expanding collection.
2. Expand Google Cloud across product histories and use CloudIR-Bench's 176 IDs as additional leads. Deduplicate canonical URLs and incident chains across products and against the Day 6 corpus. Favor recent first-party reports for the test pool.
3. Use Chu et al.'s cleaned corpus as a reserve, especially for provider coverage. Confirm dates and fixes against publisher evidence on each selected report. Observe the original providers' access and redistribution terms, including AWS's restrictions on automated site access. Keep raw reports and downloaded bundles local.

Keep the **350 verified usable reports** collection target. The previously projected 114 are an estimate. The 479 CloudIR-Bench pre-screen hits warrant a focused source pass and do not close the gap on their own. To count a record, require an attributable publication timestamp or conservatively bounded publication date for the actual text used, a stated cause, an actionable mitigation or preventive fix, and an onset-only query verified against evidence. Never substitute incident onset, resolution, or a dataset editor's save time for publication. Screen before admitting records and deduplicate again after adding upstream records.

Switch to **200 human-validated labels**. Aim for about 120 training, 33 validation and 47 test records after chronological splitting. Keep both upstream releases in the training and validation discovery pool. Freeze the test set to original-provider reports with incident onset after April 2025, with dated report evidence and no upstream or cross-provider duplicate. The prior count of 51 recent candidate URLs preceded eligibility screening and the Day 6 merge. Collect additional recent postmortems before freezing the target. A roughly 47-record test set gives wider confidence intervals and fewer observations per provider and class.

CloudIR-Bench is by Hoang Tran, Huong Ha, Tri Dang, Jeffrey Chan and Hongyu Zhang. Its repository licence is CC BY 4.0. Chu's artifact is by Xiaoyu Chu, Shashikant Ilager, Yizhen Zang, Sacheendra Talluri and Alexandru Iosup and is CC0 1.0. Credit both in derived artifacts and record which version, fields and transformations were used. Publisher text rights remain governed by the provider terms. [CloudIR-Bench release](https://github.com/hoangtnm/CloudIR-Bench) · [Chu et al. artifact](https://github.com/atlarge-research/llm-cloud-incident-extraction)

## Day 9 decision

The collection gate missed 350. The final snapshot contains 250 incident groups and a verified lower bound of 178 usable reports. First-party review found 49 recent candidates, pending human labeling, overlap screening and the chronological freeze. The Chu reserve added five unique dated training-side reports. [Day 9 gate check](day-9-gate.md)

Apply section 11 cuts in order. Drop the cross-provider experiment and the LLM-labeled training pairs. Keep RQ1–RQ3 and the 200-label cap. Spend the remaining budget on report review and temporal evaluation instead of extending Week 2. Retain the CLI or notebook demo as the fallback if Streamlit polish falls behind.

The audit processed its 100 sampled responses but only one contained a scorable symptom. The leak requirement remains open. A fresh 100-record audit needs at least 14 more eligible unseen groups and a model that can produce evidence-backed fields.
