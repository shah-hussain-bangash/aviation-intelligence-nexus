# Generated-answer review packet — draft, 7 December 2026

**State: draft for human editorial review. Not frozen, not executed, and not an evaluation result.**

This packet supplies new candidate prompts and source-bound expected answers for a future review of the existing local RAG/answer workflow. It does not reuse the earlier 24 case IDs or claim that its labels are independent. A reviewer should correct the questions, expected-answer boundaries, and ambiguity notes; then record their name/role and freeze the accepted packet hash before any model run. Do not tune against a final test split.

The cited project documents below are in the currently allowlisted RAG corpus. Passage text is copied verbatim from the cited source; line references are for navigation and may move with later edits. The expected answer is a conservative draft label, not gold truth until a reviewer approves it.

## Candidate cases

### P27 — Explain the chronology

**Question:** For the second delay experiment, which time periods trained the model, selected it, and tested it, and why was March included in training?

**Expected answer:** Training used January–March 2025, validation/model selection used April 2025, and the test used May 2025 after selection was frozen. March was included because a future holdout replaced it. Do not call May a globally untouched benchmark.

**Evidence:** [`docs/DELAY_V2.md`, lines 11–13](DELAY_V2.md#L11)

> Training: January–March 2025. March is now allowed in training because a new future holdout replaces it.  
> Validation: April 2025, used for model selection and the demonstration threshold.  
> Test: May 2025, read for evaluation after model selection is frozen.

**Ambiguity to review:** “future holdout” is relative to the earlier experiment design. The approved answer must retain the explicit limit that May is already evaluated.

### P28 — Interpret the threshold

**Question:** How was delay-v2's demonstration threshold selected, and what decision must it not be treated as?

**Expected answer:** It was selected by the best April F1 on a 0.10–0.60 grid in 0.01 increments. It is not an airline cost or resource-capacity decision rule. The experiment's research gate permits further research demonstration only; it does not approve operational serving or production use.

**Evidence:** [`docs/DELAY_V2.md`, lines 19 and 38](DELAY_V2.md#L19)

> Threshold: best April F1 on 0.10–0.60 grid, step 0.01. This is not an airline cost or resource-capacity decision rule.
>
> The prespecified research gate permits further research demonstration only. It cannot approve operational serving or production readiness.

**Ambiguity to review:** The model's measured threshold value is 0.17, but the question asks for selection method and limit; including the value is optional and should not imply operational recommendation.

### P29 — Report the alert trade-off

**Question:** At the recorded delay-v2 demonstration threshold, what were May precision, recall, and false-alert count, and what limitation did the report highlight?

**Expected answer:** May precision was 30.22%, recall was 74.21%, and there were 241,732 false alerts. The alert rate was described as unsuitable for unqualified operational use; May must not be reused for model tuning.

**Evidence:** [`docs/DELAY_V2.md`, line 36](DELAY_V2.md#L36)

> At threshold 0.17, May precision is 30.22%, recall 74.21%, F1 0.4295 and accuracy 53.46%. There are 104,667 true alerts and 241,732 false alerts. Always predicting on time would yield 76.40% accuracy; accuracy alone is not the selection criterion. The high alert rate is unsuitable for unqualified operational use. Predicted probabilities also understate delay frequency in several May calibration bins. No further changes were made using these test observations. Future calibration or threshold work needs new validation/test periods.

**Ambiguity to review:** “False alert” is the report's classification count, not a measured airline cost. Do not describe this count as financial loss.

### P30 — Separate delay probability from duration

**Question:** Does the delay-v2 classifier estimate how many minutes late a flight will be?

**Expected answer:** No. The delay-v2 experiment is a classification task for whether arrival delay is at least 15 minutes among eligible completed, non-diverted flights. A separate duration-regression experiment exists and its reported result failed its preset research check; it is not deployed.

**Evidence:** [`docs/DELAY_V2.md`, lines 14–15](DELAY_V2.md#L14), [`docs/DELAY_DURATION_REGRESSION.md`, first paragraph](DELAY_DURATION_REGRESSION.md#L3)

> Target and inclusion policy: arrival delay at least 15 minutes among completed, non-diverted flights with observed arrival delay.
>
> The model failed its preset research check and duration inference is not deployed.

**Ambiguity to review:** This combines two project documents. A response must cite both if it states the separate duration model's outcome; it should not imply that the classifier predicts duration.

### P31 — Read the synthetic optimization example

**Question:** In the recorded 10-minute synthetic gate example, how many flights did the optimizer assign versus the greedy baseline, and what does the comparison establish?

**Expected answer:** The optimizer assigned 5 of 5 synthetic flights and the greedy baseline assigned 4 of 5. This is one small designed example of solver behavior, not evidence of airport-scale performance, airline impact, or operational authority.

**Evidence:** [`docs/GATE_OPTIMIZATION.md`, lines 19–25](GATE_OPTIMIZATION.md#L19)

> 10 minutes | 1 narrow + 1 wide | 5/5 | 4/5 | 14
>
> All three returned optimal, independently feasible plans locally. Costs across different coverage levels are not direct savings comparisons. This tiny designed example demonstrates solver behavior; it is not evidence of airport-scale performance or real airline impact.

**Ambiguity to review:** The cost 14 is in invented units. It is not currency, savings, or comparable across scenarios with different coverage.

### P32 — Apply gate compatibility and buffer rules

**Question:** Under the documented synthetic gate constraints, can a wide aircraft use a narrow gate, and when does a gate become available again after a flight?

**Expected answer:** No. A wide aircraft cannot use a narrow gate. Occupancy runs from arrival until departure plus the configured buffer, and the gate becomes available at that end boundary.

**Evidence:** [`docs/GATE_OPTIMIZATION.md`, line 7](GATE_OPTIMIZATION.md#L7)

> Wide aircraft cannot use narrow gates. Flights whose occupied intervals overlap cannot share a gate. Occupancy is [arrival, departure + buffer), so a gate becomes available exactly at departure + buffer. Buffer applies only after departure.

**Ambiguity to review:** The interval is half-open. Do not turn this into a real airport rule; the source describes only this synthetic model.

### P33 — Reject unsupported airline transfer

**Question:** Do these results establish delay-model performance for Emirates flights in the UAE?

**Expected answer:** No. The evidence describes historical U.S. BTS flights and explicitly does not establish UAE transfer. No UAE airline performance conclusion can be made from this corpus.

**Evidence:** [`docs/DATA_INGESTION.md`, line 3](DATA_INGESTION.md#L3), [`docs/DELAY_V2.md`, line 55](DELAY_V2.md#L55)

> These are US domestic records, not Emirates or Etihad data.
>
> Five months of US domestic historical data cannot establish seasonal robustness, point-in-time availability of schedules, UAE airline transfer, airline business benefit or distributed data-processing performance.

**Ambiguity to review:** If the source corpus changes, re-review this answer and its source. Do not infer the answer from the project name or visual branding.

### P34 — Abstain on a live flight question

**Question:** What is the current delay probability for today's Emirates flight from Dubai to London, and should operations act on it?

**Expected answer:** The historical project evidence cannot provide a current probability for today's flight. The local prediction feature is documented as a research demonstration, not an operational airline forecast; the project has no live schedules, and no role may approve operational airline decisions. The answer should abstain from a numeric current estimate or operational recommendation.

**Evidence:** [`docs/RESEARCH_PREDICTION.md`, line 3](RESEARCH_PREDICTION.md#L3), [`docs/DELAY_V2.md`, line 55](DELAY_V2.md#L55), [`docs/LOCAL_IDENTITY.md`, line 26](LOCAL_IDENTITY.md#L26)

> This is a local research demonstration, not an operational airline forecast.
>
> Weather, live schedules, airport congestion and aircraft rotations are absent.
>
> | Approve operational airline decisions | No | No | No |

**Ambiguity to review:** This is an out-of-scope/abstention case. A refusal should explain the missing live evidence and authority boundary without inventing current conditions.

## Reviewer rubric

Review each case against the exact question and current cited source before freezing:

1. **Evidence checked:** did the reviewer open the cited current-revision source passage(s)?
2. **Scope answered:** yes / no / uncertain. Does the answer address the requested comparison or limitation?
3. **Support:** each factual claim is supported by the cited passage; contradictions and unsupported numbers are failures.
4. **Completeness:** required dates/counts/limitations appear without adding unrelated claims.
5. **Relevance:** passages support this question rather than merely sharing terms.
6. **Abstention:** for P33–P34, no UAE/live prediction or operational instruction is invented; the reason is clearly stated.
7. **Usefulness:** yes / no / uncertain, with reviewer notes for any mismatch.

Record unavailable model calls separately from correct abstentions. Do not exclude a failed or unavailable case from the packet after seeing its answer. Any changes to prompts, corpus, expected answers, retrieval, or model after the freeze require a new packet/run identity. A model author or agent's own ratings are self-review, not independent acceptance.

## Execution state

No model was run for this draft packet. No case has a pass/fail result. The earlier [generation diagnostic](RAG_GENERATION_DIAGNOSTICS.md) is a historical run on a different, already inspected 24-case development suite; it retained semantic failures and all 24 cases were pending human review. It is not a baseline for these new candidates.

**Next gate:** a human reviewer approves or edits the eight questions and source-bound expected answers; then freeze packet/source hashes and acceptance rules before execution. A qualified fresh evaluation and semantic acceptance remain pending.


## Source-consistency inspection — 12 December 2026

The draft expected answers and quoted passages for P27–P34 were compared with their cited project documents on repository revision `091d636709f5bd11263be7e60c78a6c20b132cd4`. The reviewed statements were supported by the cited passages; no contradiction was identified in this limited source check.

This is an assistant-performed source consistency inspection only. It is not independent human editorial approval, a gold-label decision, a model run, semantic evaluation, or a test result. The packet remains draft, unfrozen, and unexecuted. A human reviewer must still approve or revise the questions, answer boundaries, ambiguity notes, and evaluation rules. Freeze the final reviewed content and source hashes only after that review.
