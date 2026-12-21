# Annotation friction

Source terms and robots policies were reviewed on 21 December 2026. See [sources.csv](sources.csv) for the source-level decisions.

## Records 1–10

- IM-001 symptoms and times. The dashboard start marks the facility event, while the incident timeline places the first documented VM and disk unavailability later.
- IM-001 trigger and root cause. The pipe leak and shutdown initiated the incident. Replica placement independently explains why it became a regional outage.
- IM-002 start and duration. The dashboard window conflicts with times in the narrative updates. Use the displayed incident window and record the conflict here.
- IM-002 root cause and mitigation. The certificate finding is preliminary. The recovery notice omits both the response action and preventive work.
- IM-003 symptoms. The mini report combines API errors with the quota-update diagnosis. The full report supplies a clean onset symptom.
- IM-003 start and duration. The mini report covers the main API outage. The dashboard window used in the record extends through residual product impact.
- IM-003 trigger and root cause. The invalid policy write activated a defect deployed two weeks earlier. Restarts later strained the policy datastore.
- IM-004 timing. The detailed timeline gives 07:41 and 4 hours 11 minutes. The header begins at 07:42.
- IM-004 symptoms. The scope expanded in a later addendum. Use it to describe what customers could observe during the original incident.
- IM-004 trigger and root cause. Disconnecting fiber started the outage. Maintenance instructions omitted the sequencing and checks intended to preserve redundant links.
- IM-005 root cause. The resolution states that a protective change was reverted. The precise network mechanism remains undisclosed.
- IM-006 root cause and mitigation. A database component failed and was restored. The report omits the initiating event and repair procedure.
- IM-007 long-term fix. The provider is investigating resilience improvements without naming a preventive action.
- IM-008 root cause and mitigation. An early status update suspected a dependency. The final report identifies internal request routing and gives no specific recovery action.
- IM-009 mitigation and root cause. The resolution confirms service recovery without naming an action or the cause.
- IM-010 duration and mitigation. The feed timestamps track incident reporting. The recovery notice gives no customer-impact end time, and service scaling addresses the backlog.

## Records 11–20

- IM-011 root cause. The new namespace activated a latent canary defect. Retry load and protective throttling prolonged impact and belong in secondary classes.
- IM-011 duration. The 54-minute window is for the main IAM incident. Several downstream services recovered later.
- IM-012 start time. The electrical fault preceded the recorded customer-impact start by seven minutes. Use the customer-impact start.
- IM-012 trigger and root cause. A utility cable failed during maintenance, while pre-existing generator-control logic prevented backup power from taking over.
- IM-013 trigger and root cause. The report confirms the arc flash and cooling loss. The mechanism that caused the arc flash remained under investigation.
- IM-014 duration. The full postmortem gives a narrower customer-impact window than the header. Use the detailed customer-impact window.
- IM-014 root cause. A fiber maintenance action reduced capacity. Automated redistribution failed and congestion amplified the impact.
- IM-015 duration. Workflows recovered at a stated time and notifications recovered shortly after another time. The exact end of total impact is missing.
- IM-015 trigger and root cause. Connection failures were the immediate event. Capacity and retries explain the subsequent saturation, with no evidence ordering the two contributors.
- IM-016 symptoms. Expired-link wording exposes the causal mechanism. Describe intermittent download failures in the query and retain cache details in the cause.
- IM-017 root cause. Redis becoming unresponsive is sufficient to identify a data-layer failure. The precise reason the node failed remains open.
- IM-018 root cause. The report identifies failing authentication to an external service. Its underlying authentication mechanism is undisclosed.
- IM-019 mitigation and root cause. The provider reports an unidentified fix and confirms recovery. The published updates never name the diagnosed cause.
- IM-020 mitigation and duration. Core traffic mostly recovered at 14:30 UTC. The full recovery endpoint, 17:06 UTC, drives the duration.
- IM-020 trigger and root cause. Database permissions changed the generated configuration. The proxy's size handling turned the enlarged configuration into an outage.
