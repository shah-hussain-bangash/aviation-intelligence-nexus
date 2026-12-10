# Phase 2 data-science objective decision

**Working scope selected 10 December 2026 for continued local portfolio development:** retrospective descriptive delay exposure by airport, route and month using the retained U.S. BTS reporting sample. A portfolio reviewer/analyst is the assumed reader of these historical descriptions; no airline decision user or operational use has been approved. Source-purpose/rights, authoritative airport mapping and business-relevance approval remain open. This is not a forecast, airline operational decision support, source-rights determination or airline approval. No new source or model is authorized by this working scope.

## Evidence already available

- The retained U.S. BTS archive window is January–May 2025, covering 2,835,101 reported rows across five monthly archives. The January preparation produced 31 eligible JFK daily observations; the monthly comparison reports 42,563 JFK records across 151 eligible days.
- The BTS archive is published by reporting month. The local preparation records when its archive was actually observed; it does not prove those records were available at the historic flight or forecast-decision time. Therefore the retained workload data supports retrospective description, not next-day forecast validation.
- The existing delay-v2 model and its June 2025 evaluation are already frozen and consumed. They must not be retuned or reused as a fresh holdout. Any new predictive evaluation needs later, genuinely unused observations and a predeclared protocol.
- Source-purpose approval, rights review, authoritative airport mapping and representative UAE operational data have not been established.

## Objective candidates

| Candidate | What it would answer | Evidence and dependency | Current disposition |
| --- | --- | --- | --- |
| Retrospective delay exposure by airport, route and month | Where reported completed flights had higher observed delay rates in this sample | Reuse retained, receipt-bound BTS monthly views; clearly label the U.S. reporting subset and observed period; compare denominators and missing coverage | Technically supportable as descriptive research; source-purpose review and business relevance still need approval |
| Flight-level arrival-delay risk at a stated decision time | Which eligible flight scenarios have elevated risk of arrival delay ≥15 minutes | Define when the decision is made, prove each input is available then, approve a later unused chronological evaluation window, and set baselines/cohorts/metrics before evaluation | Not ready for a new model evaluation; June is consumed and the retained BTS publication time is not a live feature-availability record |
| Next-day airport workload forecast | Expected completed departures or delay workload for an airport on the following day | Obtain an authorized schedule/operations feed with point-in-time snapshots and publication timestamps; define coverage, target, horizon, seasonal baseline and capacity-planning use | Blocked on a timely, authorized operational source; monthly BTS data alone is insufficient |

## Decision required before predictive development

Record one primary objective and its intended decision user. For predictive work, the decision record must name:

1. Prediction unit, target definition and forecast horizon.
2. Decision timestamp and the source timestamp proving when every feature became available.
3. Authorized source, permitted purpose, geography, coverage and known exclusions.
4. Baseline, cohort slices, primary metric, acceptable error trade-offs and evaluation protocol.
5. A chronological evaluation window untouched by prior fitting, tuning or reporting.
6. Whether output is retrospective research, human-reviewed decision support, or another explicitly authorized use.

Until those fields are agreed, continue only descriptive analysis and source/quality-contract work. Do not refit delay-v2, reopen the June evaluation, infer real-time feature availability, or use the outputs for airline operations.
