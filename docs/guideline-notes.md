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
