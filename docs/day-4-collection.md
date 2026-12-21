# Day 4 collection coverage and yield

Snapshot checked 21 December 2026. Feed windows use Atom entry publication dates. The public feeds roll forward, so these windows measure what was available during this run.

| Source | Observed inventory | Sample with a stated cause and a concrete fix | Projected usable |
| --- | ---: | ---: | ---: |
| Google Cloud Compute Engine history | 91 distinct incident links | 10/10 | 91 |
| GitHub Atom | 25 incidents, 18 Nov–18 Dec 2026 | 7/10 | 17.5 |
| Bitbucket Atom | 19 incidents, 7 Jan–10 Dec 2026 | 3/10 | 5.7 |
| **Total** | **135** | **20/30** | **114.2** |

Bitbucket exposed 25 feed entries, six of which were scheduled maintenance. The sample used the first ten incidents in the observed source order after excluding maintenance. The estimate uses each provider's sample fraction multiplied by its observed inventory. This small convenience sample is a planning estimate. Three Bitbucket incident HTML pages included detailed postmortems absent from their Atom entries. The yield review used the saved HTML pages. Cloudflare contributed one manually reviewed pilot postmortem and has no collector or ten-page sample.

The observed inventories are short by at least 215 pages even at 100% yield. The measured projection is about **114 usable**, roughly **236 short** of the 350-usable gate. Expand Google Cloud collection to more product histories and deduplicate by canonical incident URL and linked summaries. Add a separate recent postmortem source with documented access terms and a stable archive. Review a ten-report sample before adding its projected yield. Continue using GitHub for rolling recent coverage and reserve Bitbucket for lower-priority breadth.

## Sample decisions

A fix can be a specific mitigation or a specific preventive action. A generic claim that responders fixed the problem or restored service is insufficient. The IDs below are suffixes of the canonical incident URLs from each provider.

| Source | IDs counted usable | IDs held out |
| --- | --- | --- |
| Google Cloud | Xs2XTHzAVC9YnafnPyzj, J5ia5t9p3g9Q5Wi7r8Ev, utF3FMFdQfwBzJcGG6vf, 8cY8jdUpEGGbsSMSQk7J, ow5i3PPK96RduMcb1SsW, SXRPpPwx2RZ5VHjTwFLx, N3Dw7nbJ7rk7qwrtwh7X, Pvq1RGrACDwogEE8hcrm, e3yQSE1ysCGjCVEn2q1h, RAGcW4N9jHRkrAjnX2v7 | None |
| GitHub | clgx3d626whl, 3frb6d8ttxj6, t1q0vzcsl87y, 07jlls0lbzmr, b88q5hs9vljn, 53t083fsgv4t, v78mpshn6902 | 0vblkkm11jp4, d3qyz0m9fr1n, 1hp0szvgfvx1. The reports give insufficient detail about the operational fix. |
| Bitbucket | s1l5qlhvlplh, mgg6br7xyc6p, vtywt50wxvtz | gfys2v5nhjfv, 926f6yhmdjgr, ldlx0fdgls28, n856qjj4f12k, 5vtp93dq1351, 0y9sqyfyl262, h51sr145gsmx. Each omits the underlying causal mechanism. |

## Rater decision

There is no confirmed second rater or candidate contact in the project record. Use the plan's fallback. The original human annotator will relabel 50 records at least two weeks after their first pass, with the previous labels hidden and the order shuffled. Compare the two passes and report agreement as self-consistency. The assistant-annotated Week 1 pilot still needs its first human review before it can be used as gold data.
