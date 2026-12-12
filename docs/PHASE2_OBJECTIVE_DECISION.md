# Phase 2 data-science objective decision

**Status: provisional working scope; source-purpose/rights and business-relevance approval remain open.** For local portfolio development, proceed with retrospective descriptive delay exposure by airport, route and month using the retained U.S. BTS reporting sample. This is not a forecast, airline operational decision support, source-rights determination or airline approval. No new source or model is authorized by this working scope.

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

## Public-source scope and reuse-policy check — reviewed 12 December 2026

Source inspection only. No archive, runtime state, application code, or test result changed in this review.

The official BTS TranStats profile describes monthly Airline On-Time Performance data reported by certified U.S. carriers meeting the stated domestic scheduled-passenger-revenue threshold. The reporting-carrier table covers nonstop domestic flights by month, carrier, origin, and destination. It identifies airport codes as potentially reusable and recommends the DOT airport ID for across-year airport analysis. This supports describing the retained data as a reported-carrier U.S. domestic sample; it does not establish completeness, operational representativeness, or the validity of this project's local rows.

Official references:

- BTS, [Airline On-Time Performance Data profile](https://transtats.bts.gov/DatabaseInfo.asp?DB_URL=&QO_VQ=EFD), including coverage, monthly frequency, table scope, and airport-code notes.
- BTS, [On-Time Statistics index](https://transtats.bts.gov/ONTIME/), which currently lists January 1995 through September 2026 availability and local-time reporting.
- Data.gov, [Performance catalog record](https://catalog.data.gov/dataset/performance-321c9), which identifies BTS, public access, and a Government Works license URL.
- USAGov, [copyright guidance for federal-government materials](https://www.usa.gov/government-copyright), which explains that federal websites can contain third-party protected material and recommends checking with the responsible agency.
- U.S. DOT, [Order 1351.34A, Data Management Policy (23 June 2026)](https://www.transportation.gov/sites/dot.gov/files/2026-07/DOT_1351.34A.pdf), which supersedes the 2017 order cited in the previous version of this section.

Order 1351.34A is a DOT personnel/data-management policy. Its scope includes certain outside-party data when DOT intends to use or disseminate that data; it also says DOT-regulated entities' or funding recipients' use of data is outside its scope and remains subject to applicable law and policy. Its open-by-default and licensing provisions describe DOT's responsibilities. They are not, by themselves, a third-party grant of rights for this portfolio or proof that a catalog license applies to a separate archive series.

The Data.gov “Performance” record is related catalog metadata, but it does not identify the exact TranStats “Reporting Carrier On-Time Performance (1987-present)” January–May 2025 ZIP files. Public accessibility and a catalog license URL are not sufficient to establish that those exact monthly archives, carrier-submitted material, international reuse, public redistribution, commercial use, or transfer to an airline have the same terms.

**Status remains unverified.** The project’s 12 December source-rights review records that an inquiry about these exact archives and intended aggregated portfolio use was sent on 11 December to the BTS Aviation Facts and Figures contact; a mailbox check on 12 December found no response. That contact route is not established as the rights decision-maker, and sending an inquiry is not approval. No source-specific rights determination has been received. Keep analysis retrospective and research-only. Do not publish raw archives or imply airline endorsement, operational validation, or permission for external redistribution. Preserve exact archive URLs, hashes, receipt references, and observed-at timestamps for provenance. No legal conclusion is made.

## Route-month implementation status — 12 December 2026

The selected retrospective airport/route/month objective has a separate implementation in draft [PR #88](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/pull/88), branch `analysis/private-route-month-profile`. It adds a receipt-bound CLI that checks the five retained January–May 2025 archives, prepares a fresh temporary analysis database, filters to the origin airport recorded in the source-view manifest, and writes aggregate counts and descriptive intervals only under private `.local` output. It does not read or modify the application database, expose raw flight rows, connect the dashboard, fit a model, or authorize operational use.

GitHub Actions run [48949457754](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/actions/runs/48949457754) on PR #88's reviewed head `1d568d53a9faf4035f6ea0ab73f41d06a769057b` completed successfully for validation, Ubuntu Python, Windows Python, and container smoke checks. This is code/CI evidence only; no local test was run during this status update. The earlier private route-month output in the local workspace predates the selected-origin aggregation fix and is not treated as evidence for the reviewed candidate.

PR #88 remains draft, open, unmerged, and undeployed. Reviewer confirmation of its provisional small-cell rule, an archive-specific reuse determination before public numerical display, and independent review of any private result before dashboard integration remain open. The feature is not production-ready.

## USDOT catalog landing-page follow-up — 12 December 2026

The Data.gov “Performance” record's landing page points to the USDOT portal resource ID `939q-bf5e`. The associated BTS Data Inventory page is a summary dashboard: its text says the embedded performance views contain the latest 23 months and cites the Marketing Carrier On-Time Performance table (beginning January 2018) as a source. The page describes derived dashboard views, not the exact retained January–May 2025 Reporting Carrier monthly ZIP archives ([BTS Performance inventory](https://data.bts.gov/stories/s/Performance/939q-bf5e/), [Data.gov Performance record](https://catalog.data.gov/dataset/performance-321c9)).

The USDOT portal landing/API endpoint could not be independently inspected in this review. The inventory page therefore helps identify what the catalog resource presents but does not prove the portal's underlying data schema, byte identity, or archive-specific reuse terms. This is not a replacement raw-data source for the current route-month analysis and does not resolve licensing. Keep the exact-archive rights and public-display gates **unverified**; no data was downloaded, imported, or published.

## Private route-month candidate rerun — 12 December 2026

A private execution used the exact `pipelines/route_month_profile.py` blob from PR #88 head `1d568d53a9faf4035f6ea0ab73f41d06a769057b` (source blob `b43e960aec2c21d499b82cb97cb841c32c6b154c`) with the retained January–May 2025 source-view manifest and accepted intake records. The selected-origin fix was active. The output is retained only in ignored local `.local` storage; route-level values and fingerprints are not published here.

Read-only post-run checks confirmed that the output's source-view hash matched the exact manifest; every group used the manifest's selected origin; the five declared periods were present; and per-group outcome counts partitioned source rows with delayed counts bounded by eligible counts. The run did not connect the dashboard or fit a model. The output retains `receipt_authenticated: false`, `source_rights_verified: false`, and `production_ready: false`.

This was a private descriptive data execution and integrity review, not a test-suite run, legal determination, human display-policy approval, independent qualification, or production release. The earlier all-origin output is stale and must not be used. Do not publish or integrate the new numerical result until the archive-specific reuse and display-rule gates are resolved.
