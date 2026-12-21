# IncidentMatch annotation guideline v0.2

Use this draft with the [20 pilot records](../data/hand/records.jsonl) and the [annotation notes](guideline-notes.md). Each JSONL line describes one provider incident, including later updates and postmortems on the same incident page. The assistant assigned the pilot labels by reading the reports individually. Human review is pending before the labels are used as gold data.

## Screen for usable reports

A usable report states a causal mechanism and at least one specific mitigation or preventive change. Keep all 20 pilot records for the Week 1 annotation audit. Treat reports with no stated cause or no concrete fix as ineligible for the usable corpus and held-out evaluation. Record the missing item during screening. A recovery confirmation, an unspecified fix, or a promise to investigate does not count as an action.

A provisional mechanism qualifies if the publisher describes it concretely and the annotation preserves the uncertainty. A failing upstream dependency can qualify without a diagnosis of the supplier's internals. Open the full incident page before rejecting a report from a feed. A linked page may carry a postmortem absent from the feed. Merge duplicate updates and linked incident summaries before sampling or splitting. Exclude scheduled maintenance notices unless the provider documents a distinct unplanned incident.

## Fill a record

1. Record the ID, canonical incident URL, provider and retrieval time. Use the reported start of customer impact where the report defines it. A timeline may distinguish the infrastructure trigger, first impact, main restoration, and final recovery. If the source offers competing windows, use the one that best matches the incident scope and explain the choice in the notes. Keep the provider's UTC offset. Store duration as an ISO 8601 interval when the scope and endpoints are available. For an approximate recovery notice with no bounded endpoint, leave duration empty. Preserve the precise timeline and dashboard discrepancy in the notes. Use the provider's severity only when the consulted source states it. Keep the durable postmortem timestamp or the newest included edit for time splitting. Use the final or corrected account if preliminary updates conflict.
2. Write one or two sentences of symptoms before annotating the cause. Describe failing operations, error codes, timeouts or other behavior a responder could observe at onset. A retrospective impact section can support those observations. Omit diagnoses, recovery actions, mitigation outcomes and later effects that were absent at onset. For example, describe intermittent download errors and leave the expired-link explanation in the cause field.
3. Write the trigger as the immediate event that activated the failure. Describe the underlying mechanism in root cause. Preserve qualifiers such as preliminary or suspected. Use `null` for undisclosed fields. A named failing dependency supports a dependency label even when its internal fault is undisclosed.
4. Describe response actions that reduced current impact in mitigation. Write durable prevention, detection or resilience changes in long-term fix. Use `null` when a provider merely says the incident was resolved, promises a fix without details or leaves a field undisclosed. Record an explicit recovery without intervention if the report gives that detail.
5. Add evidence spans to each supported field. Keep customer-visible symptoms, trigger, cause and recovery in your own words. Use the source URL and offsets to make the judgment auditable.

`published_at` records when the text used for annotation was available. For Google Cloud, use the newest update cited in the record. For GitHub and Bitbucket, use the Atom entry's update time as a conservative bound for edits to its narrative. When only a publication date is available, compare it at the end of that date in UTC for temporal eligibility. `services` lists the services discussed in the annotation and can be a subset of the provider's affected product list.

## Assign classes using section 6

| Code | Definition | Example from the pilot |
| --- | --- | --- |
| C1 | Credential or certificate expiry. A token, key or certificate loses validity at the end of its lifetime and prevents normal operation. | IM-002. Google provisionally attributed the Apigee admin login outage to an expired certificate. |
| C2 | Configuration change. A setting, policy, flag or configuration-data change makes a live system operate incorrectly. | IM-016. A cache policy change apparently let cached release redirects outlive the download links. |
| C3 | Software or automation defect. A code regression, latent defect or incorrect automated action is earlier in the causal chain and would have prevented the incident if corrected. | IM-003. Service Control had a latent null-handling defect that turned a later policy update into a widespread crash loop. |
| C4 | Capacity or traffic overload. Demand, retries, quota or competing work exhausts a resource needed to serve requests. | IM-015. Limited capacity and aggressive retries saturated an internal GitHub service and delayed workflows and deliveries. |
| C5 | Dependency failure. An upstream service outside the affected component fails or becomes unavailable and disrupts its consumers. Prefer a more specific class when the report establishes an earlier mechanism within incident scope. | IM-007. Copilot requests to one model failed while the upstream provider was unavailable. |
| C6 | Network and DNS. A fault in connectivity, routing, name resolution or load balancing prevents traffic from reaching its intended destination. | IM-008. A GitHub request-routing failure prevented some requests from reaching Copilot Connectors. |
| C7 | Data layer. A database, cache, storage, replication or failover mechanism fails below the application layer. | IM-017. An unresponsive Redis node interrupted GitHub Actions workflows. |
| C8 | Hardware, power or cooling. A physical facility, electrical, thermal or equipment fault initiates customer impact. | IM-001. A cooling pipe leak led to a building shutdown that took VMs and disks offline. |
| C9 | Security event or protective control. Malicious activity or a protective action directly causes a service disruption. | IM-005. GitHub's anti-abuse network change interrupted legitimate Git pushes and LFS operations. |
| C10 | Other or undetermined. A usable report states a mechanism outside C1–C9 or supports a genuine ambiguity between classes after the tie-break. Document the reason. | The 20-record pilot has no eligible C10 example. |

### Tie-break exercise

Choose the earliest supported cause that would have prevented the incident if corrected or removed. Use secondary classes for documented contributing mechanisms. Judge prevention against the incident's full customer impact, including the first affected service. Keep the order of the causal chain in the explanation.

| Report | Counterfactual tested | Result |
| --- | --- | --- |
| IM-001 | Fixing replica placement would have preserved regional quorum. Affected zonal VMs and disks would still have gone offline after the fire. Preventing the cooling leak avoids both the physical outage and the downstream quorum loss. | C8 primary, C7 and C2 secondary. |
| IM-003 | Correct handling of missing policy fields in the earlier Service Control release prevents the crash loop when the later quota change arrives. Extra database capacity would soften the restart surge while API serving still fails. | C3 primary, C2 and C4 secondary. |
| IM-012 | With working generator-start logic, the facility could carry the critical load after losing its primary feed. The documented control misconfiguration predates the cable fault. Correcting it prevents site power loss and the resulting regional load surge. | C2 primary, C8 and C4 secondary. |

### C10 audit

IM-009, IM-010 and IM-019 were C10 under v0.1 (3 of 20, or 15%). Their Atom snapshots lacked a stated cause. The incident pages for IM-009 and IM-010 still fail the no-cause screen. IM-019's incident page includes a detailed postmortem with a causal mechanism and a concrete mitigation. Re-annotate that page for v0.2 before using it in evaluation. Keep the original 20 records and their evidence for auditability. The screened pilot reveals no eligible C10 example. Apply the concrete-fix screen separately to every candidate.

## Reopen evidence

Each span contains a basis, locator and zero-based half-open `[start, end)` character offsets relative to that locator's normalized text. Decode HTML entities, collapse Unicode whitespace runs to one space and trim the result. Count Unicode characters. Spans can cover several blocks when no one passage supports the whole label.

- `gcp-html-v1` uses the incident page. The **incident window** is the paragraph beginning with the incident start. **Affected services** starts at the affected-service list label. For update locators, match the displayed date and time. Block 0 is that date and time joined by a space. Starting at block 1, number the nonempty text segments of the description after splitting at headings, paragraphs, list items, list containers, divisions and line breaks. Inline formatting stays in the same segment.
- `statuspage-atom-v1` uses the incident entry in the [GitHub Atom feed](https://www.githubstatus.com/history.atom) or [Bitbucket Atom feed](https://bitbucket.status.atlassian.com/history.atom). Match the entry to the incident URL. Match the update by its zero-based index in display order, displayed date and time, and status. Offsets in an update begin at its body, after the status prefix, with line breaks joined by spaces. **Entry updated** uses the Atom timestamp and **entry title** uses the visible report title. If an entry ages out of the feed, use the update on the linked incident page with the same date, time and status.
- `cloudflare-rendered-v1` uses visible article text in reading order. The opening text after the bold security statement starts with the next text run. Item numbers in the remediation section are one-based. Anchors follow the article's section IDs.

Source snapshots and feed copies used for the pilot are local under `data/raw/`. Public report edits can change offsets. Record any source revision that shifts an evidence span before reusing the record.
