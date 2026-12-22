# Day 8 extraction evaluation

The batch used the original prompt and a frozen corpus of 218 incident groups. The local model was SmolLM2-135M-Instruct with Q4_K_M weights, run through llama.cpp build b13580 on loopback. Archived publisher text stayed local. The batch log records reported tokens, failure classes and evidence validation, and checkpoints by prompt, model, URL and text revision. It can resume completed attempts after an interruption.

Seed 789 selected 100 unseen incident groups for the stratified leak review and 30 additional unseen groups for the field review. The sampled groups exclude the Day 6 development pilot and unresolved near-duplicates. The frozen provider allocations are 74 Google Cloud, 19 Atlassian and 7 GitHub in the leak sample, and 23 Google Cloud, 5 Atlassian and 2 GitHub in the field sample.

The field review checks each response against the normalized source. Missing responses, incorrect nulls, unsupported claims and invalid evidence each count as field errors. The leak review separates meaningful onset symptom values from missing replies, placeholders and unsupported fragments. Unscorable outputs cannot establish a leak rate.

The revised prompt removes the literal placeholder example and asks for short supporting passages before drafting each field. The first-run prompt and sample were preserved. A second audit must use a fresh sample. After the Day 9 additions, the sampling check found 86 eligible unseen groups after excluding the development pilot, both completed review queues and unresolved near-duplicates. It did not draw a replacement audit.

The local batch path was also smoke-tested with a known response. Exact offsets, token-based cost calculation and checkpoint-based resume each passed. The local model and raw experiment files are excluded from Git.

## Batch result

The batch attempted all **218 unique groups** and validated **zero**. The first attempt for 197 groups produced a draft rejected by the validator, 12 produced malformed or empty output, and nine failed at the runner. Interrupted sessions overlapped during recovery, resulting in 36 repeat attempts. The scorer included one outcome per incident. The runner now locks the checkpoint log to prevent simultaneous resumes. The log contains 475,057 reported input tokens and 48,847 output tokens across all attempts, including repeats. Hosted inference charges were $0. Local compute and electricity were not priced.

| Field | Errors on 30 unseen reports | Error rate |
| --- | ---: | ---: |
| Symptoms | 30 | 100% |
| Trigger | 29 | 96.7% |
| Root cause | 30 | 100% |
| Mitigation | 30 | 100% |
| Long-term fix | 29 | 96.7% |

The two correct fields were null values where the source did not state a trigger or preventive action. The revised prompt passed **zero of three** evidence-validation smoke tests on development records outside the frozen accuracy and leak samples. A larger local model download remained incomplete. The baseline outputs are unsuitable for corpus annotation.
