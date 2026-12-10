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

## Official source-purpose and reuse review — 10 December 2026

This review records what the official pages inspected establish; it is not a legal opinion, data-owner approval or airline authorization.

- **Dataset scope:** BTS TranStats describes the Reporting Carrier On-Time Performance series as required or voluntarily reported on-time data for nonstop domestic flights, organized by month/year, carrier, origin and destination airport. The project's Jan–May 2025 files are therefore a U.S. reporting-carrier subset, not a complete global flight feed, Emirates data, or a complete measure of airport movements or staffing demand ([TranStats database description](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&Yv0x=D)).
- **Publication context:** BTS publishes a release-information page for TranStats. A monthly release schedule does not establish the exact public-availability timestamp of each retained archive or point-in-time availability for forecasting; the local archive observation timestamp remains the only project evidence for when this copy was observed ([TranStats release information](https://transtats.bts.gov/releaseinfo.asp)).
- **Intended use and relevance:** BTS statistical guidance calls for clear program objectives, intended audience and user needs, and addresses relevance and timeliness. This supports recording a portfolio reviewer/analyst as the provisional audience, but does not establish that the dataset is fit for airline operational decisions or that an airline stakeholder approved the use ([BTS Statistical Standards and Guidelines](https://www.bts.gov/sites/bts.dot.gov/files/2026-03/BTS-Statistical-Standards-and-Guidelines-090522.pdf)).
- **Reuse rights:** The official pages reviewed here did not provide a per-file license or explicit reuse grant for the TranStats on-time archive. BTS's separate rights-management material concerns rights in DOT-funded research deliverables; it is not evidence of a license for this archive. Public download availability alone is not treated as permission. Rights and permitted purposes for redistribution, hosted demos or commercial use remain **unverified**; obtain an authoritative rights determination before those uses ([BTS managing rights](https://www.bts.gov/ntl/public-access/managing-rights)).
- **Confidentiality distinction:** BTS's confidentiality policy describes protections for information collected under a confidentiality pledge. That policy neither establishes that this published on-time archive contains protected respondent information nor grants reuse rights for the archive ([BTS confidentiality policy](https://www.bts.gov/confidentiality)).
- **Airport calendar:** The existing JFK-to-timezone choice is an engineering inference documented in [JFK workload research](JFK_WORKLOAD_RESEARCH.md), not a verified airport-to-timezone mapping from an authoritative aviation source. The IANA timezone rules can define time transitions after a zone is selected; they do not establish that JFK belongs to that zone for this dataset's intended use ([IANA time-zone database](https://www.iana.org/time-zones)). Airport mapping authority remains unverified.
- **Governance and change control:** The working scope above is a project research decision, not an airline decision or source-owner approval. No organizational data owner, legal approver, airline sponsor or risk-acceptance authority has been evidenced. A later change to source, purpose, geography, prediction use or deployment must be recorded as a new decision with its evidence and reviewer; do not infer approval from this portfolio scope.

### Gate before expanding use

Before external hosting, redistribution, commercial use or operational interpretation, record (1) an authoritative source-rights basis and allowed purpose for the exact data series/archive, (2) an authoritative airport-to-timezone mapping and version for each airport used, and (3) the reviewer and date for those decisions. Until then, retain the U.S. historical-research label, describe only what the sample measures, and keep operational and predictive claims out of scope.

## Airport-timezone source follow-up — 10 December 2026

An official source path is now identified, but the project's JFK assignment has **not** been recomputed from it.

- BTS says its DOT Time Zones geospatial layer is the verified digital representation of current U.S. standard-time boundaries written in 49 CFR Part 71. The layer's metadata identifies it as part of NTAD, describes its compilation/update lineage (compiled 4 October 2019; updated 5 January 2023), and states unrestricted public use. The layer has standard-zone boundaries; it does not itself provide the airport-to-IANA-zone join or establish historical airport coordinates ([BTS time-zone history and source](https://www.bts.gov/explore-topics-and-geography/geography/geospatial-portal/history-time-zones-and-daylight-saving), [BTS/NTAD Time Zones layer metadata](https://www.arcgis.com/sharing/rest/content/items/5cf8b27b6e8d4e809a4414914a09202a/info/metadata/metadata.xml?format=default&output=html), [feature layer](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_Time_Zones/FeatureServer/0)).
- FAA identifies NASR as the official source for U.S. airport data and provides airport data / 28-day NASR subscriptions. The FAA U.S. AIP dated 21 March 2024 identifies John F. Kennedy International (KJFK) and gives its airport reference point as 40°38′23.741″N, 73°46′43.292″W. The project has identified this official pre-sample airport-point source, but has not retained a pinned copy/hash or run a point-in-polygon query against the BTS layer. The current FAA data dictionary also documents airport identifiers and latitude/longitude fields ([FAA U.S. AIP, JFK, AD 2.2](https://www.faa.gov/air_traffic/publications/media/2024-03-21_AIP_Basic_dtd_3-21-24.pdf), [FAA aeronautical data](https://www.faa.gov/air_traffic/flight_info/aeronav/aero_data/), [FAA NASR subscription](https://www.faa.gov/air_traffic/flight_info/aeronav/Aero_Data/NASR_Subscription/2026-10-01/), [FAA data dictionary](https://aeronav.faa.gov/Open_Data_Supp/Data_Dictionary.pdf)).
- The BTS layer expresses legal standard-time zones, while a service-day calendar also needs a specific IANA ruleset for local civil-time transitions. The project's America/New_York choice therefore still requires a documented, reviewable mapping from the airport location and standard-time zone to the IANA key, plus a check that the relevant boundary and rules applied to the historical period.
- **Current status:** authoritative boundary and airport-data sources identified; exact JFK coordinate/boundary intersection, source snapshots and hashes, historical applicability, IANA-key derivation, and independent review remain **unverified**. The prior FAA-search plus IANA-table combination in [JFK workload research](JFK_WORKLOAD_RESEARCH.md) remains an engineering inference. Do not silently relabel its existing calendar as authority-verified.

### Verification needed to close this mapping gate

For the next reviewed mapping record, pin the exact FAA airport record and BTS boundary-layer export (including effective/version metadata and SHA-256); verify the correct airport identifier and point-in-polygon result; document the relevant 49 CFR Part 71 applicability for the target dates; map the resulting zone to an IANA key and version; regenerate only a new private calendar; and retain a reviewer decision. Until those artifacts and review exist, keep the mapping authority flag false and do not use the calendar as an operational source.

