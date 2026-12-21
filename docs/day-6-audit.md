# Day 6 deduplication and extraction audit

## Corpus before reuse

The local input contained 68 dated pages. Normalization already combined updates rendered on a single incident page. The deduplication command also merged repeated snapshots by canonical URL, kept one occurrence of each repeated update, and combined the GitHub notification follow-up `fz3np48rbd0h` with its explicitly linked incident `121bhnw0ptrb`. This left **67 incident groups** before any split or upstream import. Merged groups keep their contributing URLs and the latest publication timestamp used.

Five-word shingles flagged three other pairs. All three had different impact dates and remain distinct. The Bitbucket pair shared status templates. The two GitHub pairs shared Copilot model and error wording. The review list is local; rerun it after upstream records are added.

## Prompt pilot

I applied the extraction prompt in the current assistant session to all 20 pilot reports. Nineteen inputs came from archived incident pages. IM-020 used a locally saved excerpt of the Cloudflare postmortem. The prompt inputs contain report text and instructions. The same assistant had prior exposure to the pilot, so this is a development smoke test. It does not measure an independent model's accuracy.

All 20 responses passed the five-field output validation. Each non-null field includes a locatable evidence span, and the validator rejects extra fields and therefore class labels. Against the committed pilot, field-presence agreement was 20/20 for symptoms, 19/20 for trigger, 19/20 for root cause, 18/20 for mitigation and 18/20 for long-term fix. These counts compare null versus non-null. They do not establish semantic equivalence or evidence sufficiency.

- IM-006 and IM-018 illustrate the stricter action rule. A report saying a component was restored or authentication recovered provides no concrete repair step. IM-018 also gives a general prevention direction without naming the change.
- IM-019 differs because the HTML postmortem adds a trigger, mechanism and prevention steps missing from the earlier Atom-based reference.

## Initial leak review

I reviewed the 20 generated symptom values against their extracted causes and fixes. **0 of 20** symptom values contained a cause or a fix. The review checked for explicit wording and causal paraphrases. In particular, the IM-016 symptom names intermittent downloads and omits the cache settings and expired links. IM-019 names late and missing jobs and omits the scheduler traffic surge and scaling response. The sample is small and was reviewed by the extracting assistant. Continue the plan's broader leakage audit as new reports are screened.

## Reproduce locally

Run `python -m pipeline.deduplicate` on the normalized archive, then `python -m pipeline.extraction prepare`. The pilot also uses the original IM-020 report excerpt in `data/raw/cloudflare-pilot.txt`. Apply the prompt to each input and place one object per incident in `data/raw/pilot-extraction-responses.jsonl` with `incident_id` and `response`. Run `python -m pipeline.extraction validate` to resolve the quoted evidence to character offsets and compare field presence with the pilot. The experiment inputs, evidence quotations, and outputs stay under ignored `data/raw/`.
