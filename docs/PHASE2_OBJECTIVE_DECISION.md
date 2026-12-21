# Phase 2 data-science objective decision

**Working scope selected 10 December 2026 for continued local portfolio development:** retrospective descriptive delay exposure by airport, route and month using the retained U.S. BTS reporting sample. A portfolio reviewer/analyst is the assumed reader of these historical descriptions; no airline decision user or operational use has been approved. Source-purpose/rights and business-relevance approval remain open. For JFK, the standard-time boundary assignment is now backed by an official-source point-in-polygon check; the IANA-zone derivation and independent review remain open. This is not a forecast, airline operational decision support, source-rights determination or airline approval. No new source or model is authorized by this working scope.

**Source-purpose inquiry status (14 December 2026):** a request for reuse guidance was sent to the BTS Aviation Facts and Figures Program on 11 December. No reply was present in the connected Gmail search when checked on 14 December. Silence is not permission or a rights determination; public-display and redistribution approval remain pending.

## Evidence already available

- The retained U.S. BTS archive window is January–May 2025, covering 2,835,101 reported rows across five monthly archives. The January preparation produced 31 eligible JFK daily observations; the monthly comparison reports 42,563 JFK records across 151 eligible days.
- **Existing descriptive implementation:** the [five-month JFK workload comparison](WORKLOAD_MONTHLY_COMPARISON.md) records 42,563 reported JFK records, 42,013 eligible completed departures, and 7,591 departures delayed at least 15 minutes across 151 eligible days; it documents per-month denominators, source bindings, date-resampling ranges and coverage limits. A separate [directional-route history view](HISTORICAL_ROUTE_LOOKUP.md) compares defined historical cohorts. These are distinct retrospective research views, not a joined airport-route-month panel, a causal/trend test, a forecast, or an operational airline product. The route view and monthly airport comparison do not close the source-rights, source-purpose, or business-relevance gates.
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
- FAA identifies NASR as the official source for U.S. airport data and provides airport data / 28-day NASR subscriptions. The FAA U.S. AIP dated 21 March 2024 identifies John F. Kennedy International (KJFK) and gives its airport reference point as 40°38′23.741″N, 73°46′43.292″W. A local point-in-polygon check against the BTS Eastern polygon and an ArcGIS spatial-intersection query both returned the single Eastern feature. The FAA PDF itself was not retained or hashed; the exact source URL and canonical point-record hash are recorded in the verification section below. The current FAA data dictionary also documents airport identifiers and latitude/longitude fields ([FAA U.S. AIP, JFK, AD 2.2](https://www.faa.gov/air_traffic/publications/media/2024-03-21_AIP_Basic_dtd_3-21-24.pdf), [FAA aeronautical data](https://www.faa.gov/air_traffic/flight_info/aeronav/aero_data/), [FAA NASR subscription](https://www.faa.gov/air_traffic/flight_info/aeronav/Aero_Data/NASR_Subscription/2026-10-01/), [FAA data dictionary](https://aeronav.faa.gov/Open_Data_Supp/Data_Dictionary.pdf)).
- The BTS layer expresses legal standard-time zones, while a service-day calendar also needs a specific IANA ruleset for local civil-time transitions. The project's America/New_York choice therefore still requires a documented, reviewable mapping from the airport location and standard-time zone to the IANA key, plus a check that the relevant boundary and rules applied to the historical period.
- **Current status:** official JFK point-to-Eastern-boundary match verified locally from the cited point and retained normalized BTS geometry response. The original FAA/IANA-only mapping in [JFK workload research](JFK_WORKLOAD_RESEARCH.md) was an engineering inference at the time and remains a historical record of that earlier run. The point's FAA PDF bytes, raw network response bytes, historical boundary applicability, IANA-key derivation, and independent review remain **unverified**. Do not label this as airline-approved or operationally qualified.

### Verification needed to close this mapping gate

To close the remaining mapping gate, retain or independently checksum the official FAA point source and raw BTS boundary response, document the applicable 49 CFR Part 71 version for January 2025, review the Eastern-to-America/New_York IANA choice and tzdata version, and obtain a recorded independent review. Keep the mapping authority flag false for operational use until those steps are complete; do not replace the existing private calendar without a reviewed decision.

## JFK source-backed zone mapping check — 10 December 2026

This was a source and artifact verification, not a model or production test. It did not change the application, the prior private calendar, any database or deployment.

- **Airport point:** The FAA U.S. AIP Basic, 21 March 2024, AD 2.2 lists KJFK's reference point as 40°38′23.741″N, 73°46′43.292″W. The canonical JSON record constructed from that cited point has SHA-256 `d06f482035393d7e7ab60b5012ffba11da5d7c48fa7243f9f9d76af44059ecb8`. This is a hash of the point record, not of the FAA PDF bytes ([FAA AIP source](https://www.faa.gov/air_traffic/publications/media/2024-03-21_AIP_Basic_dtd_3-21-24.pdf)).
- **Boundary input:** The [BTS/NTAD Time Zones layer](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_Time_Zones/FeatureServer/0) describes the dataset as derived from 49 CFR Part 71. The service metadata reports a data edit time of 2024-06-28 14:32:39.797 UTC. The retained, normalized layer metadata response hashes to `754fa18ff9623f4c566984b842ac4f5e0de347f507ccf1d4844411970fba13b1`; the retained Eastern feature geometry response hashes to `917265865e7095c1eea02930743197848788eb57bc5b5b4a9836427e20d8f87e`.
- **Spatial result:** The FAA point converted to longitude `-73.7786922222222`, latitude `40.6399280555556`. A local even-odd point-in-polygon calculation over the retained Eastern geometry found one containing ring among five. A separate ArcGIS spatial-intersection query returned exactly one feature: `fid=2`, zone `Eastern`, standard offset `-05:00`. Both results agree.
- **Calendar reproduction:** IANA tzdata package `2026.6` contains the zone1970.tab New York representative entry for `America/New_York`; that table file hashes to `5f23781702bf51408ff1581daa109ab3b9257fb433b1554e579d92172892c0cf`. The previously pinned TZif file hashes to `d7f2206b3a45989fc9ad63d558922532fa7352280d5f87176bf1db79cb1d1fa9`, matching the earlier calendar-generation record. It reproduces all 31 retained January 2025 JFK daily UTC windows; the January offset is UTC−05:00 ([IANA zone table](https://data.iana.org/time-zones/tzdb/zone1970.tab)).
- **Evidence retained:** The private files are under `.local/timezone-authority-review/`; the verification record is `jfk-eastern-zone-check.json`. The geometry and metadata were saved as normalized JSON after PowerShell deserialized and reserialized the service response, so their hashes are not original HTTP-wire hashes. The FAA AIP PDF was not downloaded or retained.
- **Conclusion and limits:** The specific JFK point's standard-time zone assignment to Eastern is source-backed and geometrically verified. Selecting `America/New_York` from the airport's New York identity and the IANA representative-zone table remains a documented engineering mapping, not an IANA airport certification. This check does not independently reconstruct the historical CFR text, supply an independent reviewer, settle BTS flight-data reuse rights, or approve airline/operational use. The original calendar and authority/production flags are unchanged; production readiness remains false.



## Current DOT policy and dataset-specific reuse check — 10 December 2026

This follow-up updates the reuse review against the policy currently in force at the review date. It is source inspection only, not legal advice, rights approval, or a runtime test. Reviewed project revision: `978c2f38d9c23bcb681e3ac21b65c87b8723e702`.

- **Policy currency:** DOT Order 1351.34A, dated and effective 23 June 2026, cancels the 13 July 2017 DOT Data Management Policy. The 2026 order governs DOT personnel's use of data, including data DOT collects, stores, acquires, generates under contract or with AI, processes, uses, or sponsors. The older 2017 order must not be cited as the current DOT policy ([current DOT Order 1351.34A](https://www.transportation.gov/sites/dot.gov/files/2026-07/DOT_1351.34A.pdf)).
- **Policy-level openness:** The current order directs DOT to make data open by default except where prohibited, follow privacy/confidentiality/security requirements, and apply the least restrictive open license to data and data assets. It also says DOT will seek least-restrictive terms when acquiring data for its own use. These are DOT data-management directives; the order does **not** itself identify the license attached to this specific public BTS archive, show that a particular license was applied to it, or grant this project separate source-owner approval.
- **TranStats terminology:** The on-time data download interface offers a “Term” selection, and TranStats Help states that the resulting terms file contains terms and definitions related to the data table. That is a glossary/data dictionary, not a reuse license or legal terms-of-use statement ([TranStats on-time download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=FGJ), [TranStats Help](https://www.transtats.bts.gov/showHelp2.asp)). The table description and release information establish the series scope and publication context, not a license ([Reporting Carrier On-Time Performance table description](https://www.transtats.bts.gov/Tables.asp?6noyr_vq=LKD), [TranStats release information](https://transtats.bts.gov/releaseinfo.asp)).
- **Revised rights status:** The reviewed official TranStats interface and help page do not state a dataset-specific license or explicit reuse grant. Therefore the earlier status remains **unverified** for this project: redistribution, public hosting, commercial use, and external reuse are not authorized by the evidence reviewed here. The 2026 DOT policy makes clear the policy direction for DOT-managed data, but it is not enough to resolve the archive-specific rights question.
- **Decision needed:** Before those uses, obtain a dataset-specific rights statement or authoritative written determination from the responsible source office and record its scope (copying, redistribution, modification, commercial use, attribution, and any restrictions). Do not treat public download availability or the TranStats glossary as that determination.



## Related Data.gov catalog license metadata — 10 December 2026

This follow-up records a related official catalog entry found during the source-specific reuse search. It does not change the archive rights decision. Source inspection only; no code, data, or runtime state changed. Reviewed project revision: `a777b1393cb9d0e2ed3ce64829a8edc3f11f258d`.

- Data.gov's DOT record for BTS's **Performance** dataset describes “Carrier on-time performance and causes of delay,” marks access public, and lists `https://www.usa.gov/government-works` as the license URL. Its linked landing page is a distinct BTS Aviation Facts and Figures catalog item; the record does not identify the TranStats “Reporting Carrier On-Time Performance (1987-present)” monthly ZIP archives or their exact 2025 files ([Data.gov Performance record](https://catalog.data.gov/dataset/performance-321c9), [recorded landing page](https://data.transportation.gov/d/939q-bf5e)). The similarity of subject matter is not enough to assert that the catalog license applies to the project's raw TranStats archives.
- USAGov explains that a government website can include third-party protected material and advises checking with the responsible agency/program. It defines a U.S. government work by who created it and under what duties, notes publicity/privacy rights and attribution conditions, and cautions that copyright treatment can differ internationally. A catalog license field is useful evidence for the cataloged asset but does not by itself prove authorship, chain of rights, or coverage of a different file/archive ([USAGov copyright guidance](https://www.usa.gov/government-copyright)). This matters for this portfolio's prospective use from the UAE, but is not a jurisdiction-specific legal assessment.
- **Rights result remains unchanged:** the DOT catalog record is an adjacent dataset-level signal, not a demonstrated license for the exact TranStats source archive retained by this project. No archive-level reuse grant has been located, and redistribution, external hosting, commercial use, and operational reuse remain **unverified**. Do not relabel or redistribute the retained archive on the basis of this related catalog record.
- **Next evidence step:** seek written clarification from the BTS contact responsible for the cataloged item or TranStats source, explicitly naming the Reporting Carrier On-Time Performance table and the exact monthly archive files, and ask whether the cataloged Government Works license covers those files and any relevant third-party content. No inquiry was sent as part of this review.



## Proposed joined airport-route-month descriptive view — 10 December 2026

This is a **proposed analysis contract**, not a claim that a joined panel has been implemented or approved. Reviewed project revision: `13b807a2b890be3275d15afe567d6ec4fc5ee361`. It uses only the already retained January–May 2025 BTS reporting archives; it does not authorize another source, raw-data publication, model fitting, or operational use.

### Candidate contract

- **Unit and grouping:** one directional origin-to-destination route within a reporting month, with reporting carriers combined. Use the archive's documented `FlightDate`, `Origin`, and `Dest` fields as the source grouping values. Preserve source month and airport/route codes; do not infer a complete airport workload from records for an individual route.
- **Outcome:** departure delay of at least 15 minutes, using the BTS `DepDelay` field. The denominator is flights in the same route-month with `Cancelled = 0`, `Diverted = 0`, and an observed `DepDelay`. Retain and report source rows, cancellations, diversions, and missing delay values separately so ineligible records are not silently counted as on-time.
- **Comparison:** report each route-month's eligible count, delayed count, rate, exclusions and archive identity. Any reference-month difference is descriptive only. Do not rank routes as operational risks or label month-to-month changes as improvement, deterioration, causation, statistical significance, or forecast performance.
- **Lineage and quality:** bind each view to its accepted intake receipt, exact archive hash and declared reporting period; reconcile archive rows and duplicate identities before aggregation; expose unknown/missing period coverage rather than interpolating it. Keep artifacts in private local research state while source rights and publication purpose remain unresolved.
- **Boundaries:** a route-month descriptive table is not a prediction at a decision time. It does not prove all airport operations are represented, and route-level monthly records cannot substitute for authorized schedules, resource capacity, or operational performance data. No airline or airport authority approval is evidenced.

### Acceptance gates before implementation or publication

1. Check the actual retained archive schema and official data dictionary for the fields and flag meanings; fail closed if a schema or meaning differs.
2. Agree an explicit minimum cell size and missingness display policy before reviewing comparative outputs; do not tune it after inspecting differences.
3. Independently reconcile a small hand-calculated route-month sample and total eligible/excluded counts to the exact source rows and receipt-bound archive.
4. Keep calculations read-only and isolated; do not alter the primary database, model, June evaluation, saved decisions, or dashboard deployment.
5. Before publishing data-derived route-month results, resolve the exact archive's reuse rights and record the purpose/reviewer decision. Until then, only code/method documentation may be proposed publicly; results remain private.

**Status:** proposal only. The current repository has an airport-month comparison and a separate route-history view, but not this combined route-month panel. Source rights, minimum cell-size policy, and project-reviewer acceptance remain open. No route-month panel or new output was created in this increment.

## BTS field-definition and importer contract review — 10 December 2026

Source and code inspection reviewed at project revision `9609d2da3ffc25888716d0564118078344038d15`. The official TranStats field listing defines `FlightDate` as the flight date; `DepDelay` as the difference between scheduled and actual departure time (early departures are negative); `DepDel15` as the departure-delay indicator for 15 minutes or more; and `Cancelled` / `Diverted` as indicators where 1 means yes. It also warns that airport attributes can change and airport codes can be reused, and points to time-specific airport sequence IDs for that reason ([official BTS Reporting Carrier On-Time Performance fields](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ)).

The existing [`pipelines/import_bts.py`](../pipelines/import_bts.py) requires and normalizes `FlightDate`, `Origin`, `Dest`, `DepDelay`, `Cancelled`, and `Diverted`. It does not currently require or retain `DepDel15`, `OriginAirportSeqID`, or `DestAirportSeqID`. Therefore the candidate metric must be computed from observed `DepDelay >= 15` while excluding cancelled, diverted, or missing-delay rows; a raw-file verification should compare that calculation with `DepDel15` if the field is present. The retained January–May 2025 scope is narrow enough to describe code-based grouping as a 2025 archive view, but the current importer is not suitable evidence for broad multi-year airport identity without adding time-specific identifiers.

**Verification boundary:** this check compared the official field definitions with repository source; it did not read or rescan the retained ZIP files, run the importer, or execute tests. Earlier historical CSV-to-receipt reconciliation remains separately documented in [the monthly comparison](WORKLOAD_MONTHLY_COMPARISON.md), with its original run revision and scope. Acceptance gate 1 is therefore only **partially satisfied** for this proposed view: field meanings and current code mapping are documented, while a fresh raw-schema/`DepDel15` consistency check remains unrun.

**Status:** no implementation or data output was created. Keep the joined view proposal-only until raw-schema consistency, a predeclared minimum-cell policy, source-rights review, and project-reviewer acceptance are addressed.

## Raw archive schema check attempt — 10 December 2026

At the reviewed project revision `4eef2fb3abc847afa59dabbdfa72d751bb101308`, I attempted to retrieve the exact January 2025 BTS source archive from its official URL for a private header and `DepDel15` consistency check. The connected Windows computer's PowerShell request and a `curl.exe` retry both failed with a connection reset before producing a complete archive. A project-tree check found no matching `2025_1.zip`; a direct check of the newly reserved review location confirmed no archive file remained.

**Result:** no raw schema was inspected and no `DepDel15` consistency values were computed. No data were imported, no test suite was run, and no code, application state, model, or deployment changed. This is a network/source-availability blocker, not a passed check. Resume only when the exact retained archive is available locally or the official source connection succeeds; compare its SHA-256 to the previously recorded archive identity before parsing.

## Official BTS support route for the open rights question — 10 December 2026

TranStats' official Contact Us page lists the general customer-support mailbox `answers@dot.gov`; its on-time database profile also directs users to TranStats Customer Support. This is a **support-routing contact**, not evidence that the mailbox is the data owner, copyright counsel, or the official decision-maker for reuse rights ([TranStats Contact Us](https://transtats.bts.gov/contactus.asp), [BTS on-time database profile](https://transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&Yv0x=D)).

If the project owner chooses to seek clarification, ask Customer Support to route a written request to the responsible source office and name the exact “Reporting Carrier On-Time Performance (1987-present)” TranStats table and exact January–May 2025 archive files. Ask whether the Data.gov “Performance” catalog entry's Government Works license applies to those raw monthly archives; whether any third-party rights, attribution, or use conditions apply; and whether redistribution, public portfolio hosting, commercial use, and use from outside the United States are covered. Do not rely on a generic catalog label unless the response explicitly addresses this source series and these intended uses.

No message was sent. No rights determination was received. Source rights remain **unverified**, and the support address must not be represented as an approver.

## Proposed route-month small-cell and missingness display rule — 11 December 2026

This proposal uses an existing project convention; it is not yet a reviewer-approved policy and does not authorize public route-month results. The current route-history view retains counts/denominators and nominal 95% Wilson score intervals, leaves zero-observation rates unavailable, and applies cohort support thresholds only to its specific comparison ([route lookup definitions](HISTORICAL_ROUTE_LOOKUP.md), [`services/api/route_history.py`](../services/api/route_history.py)).

- Do not suppress or omit a route-month solely because its sample count is small. Always show source rows, excluded/cancelled/diverted/missing-delay counts, and the eligible event numerator and denominator.
- Calculate a rate and nominal Wilson interval only when the eligible denominator is greater than zero. For a zero denominator, show the count and mark rate/interval unavailable; never convert missing or unavailable outcomes to zero.
- Keep low-volume cells out of rankings and operational recommendations. Present counts and the interval beside each rate; state the independent-binomial assumptions and that repeated routes, shared conditions, and reporting coverage limit interpretation. Do not treat interval overlap or month differences as a significance test.
- Do not transplant the existing route lookup's 200/50 cohort support values: its documentation says these are specific to that segmentation comparison, not general acceptance criteria.

The rationale is transparency: a generic suppression cutoff would be arbitrary for this descriptive use and would hide the amount of evidence. This does not settle source rights or public-release permission. **Status: proposed; project reviewer acceptance remains open.** Before implementation or public display, the project reviewer should accept or revise this rule and the stated caveats.


## BTS on-time reporting office contact identified — 11 December 2026

An official 2026 BTS technical directive identifies the Office of Airline Information (OAI) and lists `ontime.support@dot.gov` for questions about the directive and assistance with carrier on-time reporting. This is a more specific contact route for the on-time program than general TranStats customer support ([BTS Technical Directive No. 40, 2026](https://www.bts.gov/explore-topics-and-geography/modes/aviation/number-40-technical-directive-reporting-time)).

**Boundary:** the directive addresses carrier reporting obligations and related assistance. It does not say this mailbox decides copyright or licensing questions for the public TranStats monthly archive, and it does not grant rights to redistribute, host, commercialize, or use the archive operationally. Treat it as a candidate routing path only: if the project owner chooses to inquire, ask whether OAI can route the exact archive-specific rights question to the responsible authority. No message was sent, no reply was received, and the source-rights status remains **unverified**. Do not represent OAI or the mailbox as an approver without an explicit source-specific written determination.



## BTS provider-office and support-channel distinction — 11 December 2026

The current official TranStats profile identifies the **Office of Airline Information (OAI)** as the data-provider office for Airline On-Time Performance and lists `answers@dot.gov` as TranStats customer support. BTS Technical Directive No. 40 (2026) separately lists `ontime.support@dot.gov` for questions about the directive and assistance with carrier on-time reporting ([TranStats database profile](https://transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&Yv0x=D), [2026 technical directive](https://www.bts.gov/explore-topics-and-geography/modes/aviation/number-40-technical-directive-reporting-time)).

These pages identify program/provider context and support routes; neither says which official has authority to grant reuse rights for the exact public monthly archive. They do not change the prior conclusion: rights for redistribution, external hosting, commercial use, or reuse from outside the United States remain **unverified**. Any inquiry should request a routing to the responsible rights authority and an explicit written determination tied to the precise TranStats table, monthly files, and intended uses. No message was sent and no approval is implied.


## Route-month implementation boundary review — 11 December 2026

Source inspection only; no application code or data was changed and no tests were run.

- The existing dashboard route lookup calls `GET /api/v1/research/route-profile` in `services/api/main.py` and delegates to `services/api/route_history.py`. That query reports **arrival-delay** outcomes from the imported SQLite flight table, uses fixed January–March versus May 2025 cohorts (April is excluded), and applies 200/50 support thresholds belonging to that route experiment. It is not an airport-route-month descriptive view and should not be repurposed as one.
- `pipelines/import_bts.py` currently requires `FlightDate`, reporting carrier, flight number, `Origin`, `Dest`, `CRSDepTime`, `DepDelay`, `ArrDelay`, `Cancelled`, and `Diverted`. It does not retain `DepDel15` or the time-specific airport sequence identifiers. Its importer writes into the research database; using it for this candidate view would add unnecessary primary-state coupling.
- The airport workload comparison is a separate prepared daily source view. Its interface and evidence contract do not provide flight-level directional route-month groups.

**Smallest safe implementation path after the reviewer selects the display rule:** build a separate, read-only analysis command over the retained monthly archives and their intake receipts; validate the exact archive hash and period, calculate the documented departure-delay measure and exclusions, emit a non-overwriting private artifact with source receipt references, and compare a small hand-calculated route-month sample before adding any dashboard/API route. Keep raw data and numerical output out of GitHub while source rights remain unresolved. Do not modify the production database, importer, route-history endpoint, current model, or deployment for this step.

**Status:** implementation is still gated by the unaccepted small-cell/missingness display proposal. Public numeric results remain gated by archive-specific reuse rights. This section records the code boundary and a possible method; it is not implementation approval.


## Existing authenticated-read boundary for a future research view — 11 December 2026

Source inspection only; this does not set permissions for a new endpoint.

- The API middleware in `services/api/main.py` requires a valid signed-in session for API routes except login/session. It rejects unauthenticated reads, applies origin and CSRF checks to unsafe requests, and adds `Cache-Control: no-store`.
- The current `GET /api/v1/research/route-profile` is read-only and does not impose an extra role restriction after sign-in. `tests/test_route_history.py` includes an authenticated-viewer read and checks that invalid query shapes are rejected before the SQL lookup. This is evidence for that endpoint only, not a test run in this review and not an authorization decision for a new endpoint.
- The existing batch-lineage projection explicitly permits admin, researcher, and viewer roles, but includes the full intake receipt only for admin. This provides a project example of separating aggregate/evidence projection from admin-only receipt details.
- **Proposed boundary to review if the view is later approved:** return only aggregate route-month metrics to signed-in research roles, keep full intake receipts admin-only, reject all writes, enforce an exact query contract, and do not return raw flight rows. Add role-specific denial/projection checks before exposing any new endpoint or dashboard control.

Source: `services/api/main.py`, `services/api/batch_lineage.py`, `services/api/route_history.py`, and `tests/test_route_history.py`. No application or access-control settings changed.


## CSV header parsing rule for the future archive reader — 11 December 2026

A private, read-only inspection of the retained January–May 2025 monthly CSVs found identical named-field layouts plus one empty-name trailing header. In the retained files, that extra field contains no values and no rows overflow the header. Numerical and row-level outputs remain private while archive reuse rights are unresolved.

For a future reader, bind columns by their documented names, not positions. Accept an empty-name trailing column only if every row has an empty value for it; reject non-empty values under that header and any row with extra overflow fields rather than silently dropping them. Continue to validate the expected month and required named fields before aggregation. This is a parsing rule for the proposed isolated reader, not a change to the current importer or an authorization to publish results.


## Receipt selection rule for the retained five-month analysis — 11 December 2026

A private read-only lineage reconciliation matched each retained monthly source view to its explicitly referenced receipt bytes, declared period and archive SHA-256. The referenced receipt and exact local archive agreed for each month. The local intake store also contains multiple accepted receipts for the same archive bytes, so a future analysis must not select an intake receipt by period alone.

Use the receipt reference already bound into each retained source view (`run_id`, `receipt_sha256`, and `archive_sha256`), verify those exact receipt bytes and the current archive hash, then verify period and row-count consistency before parsing. Treat this as byte/metadata consistency only: the receipts are not cryptographically authenticated source-owner statements, `origin_verified` remains false, and source rights remain unverified. Do not infer archive authenticity, legal permission, or the original import event from this check. Detailed local reconciliation values remain private.


## Exact-title catalog rights search limitation — 11 December 2026

A targeted search of the U.S. Data.gov catalog and transportation-data catalog for the exact “Reporting Carrier On-Time Performance (1987-present)” series title did not surface a matching catalog record. The Data.gov CKAN package-search endpoint was not accessible through the research client, so this is an **inconclusive search**, not evidence that no catalog record or license exists. The previously identified Data.gov “Performance” item remains a separate, unlinked catalog asset and is not treated as a license for the TranStats monthly ZIPs.

No new rights evidence was found. Do not infer a license or permission from the failed catalog lookup; archive-specific reuse rights and permitted purposes remain **unverified**. No inquiry was sent.

## Data.gov license-scope recheck — 12 December 2026

Source inspection only; no archive or runtime state was changed, and no test was run.

- The current Data.gov **Performance** record identifies BTS as publisher, describes carrier on-time performance and causes of delay, marks access as public, and lists the U.S. Government Works page as its license URL. Its linked landing page is the cataloged Performance item, not an explicit identifier for the exact TranStats “Reporting Carrier On-Time Performance (1987-present)” January–May 2025 monthly ZIPs ([Data.gov Performance record](https://catalog.data.gov/dataset/performance-321c9)).
- USAGov explains that not everything on a federal website is a government work; federal pages may include third-party protected material and advises checking with the responsible agency. It also cautions against implying agency endorsement and notes that copyright protection may differ internationally ([USAGov copyright guidance](https://www.usa.gov/government-copyright)).
- **Status unchanged:** the related catalog metadata is useful evidence that one BTS on-time performance catalog item is publicly accessible with Government Works license metadata. It does not by itself establish that this separate TranStats archive series, each retained monthly file, third-party content, or the planned external/portfolio uses have the same license. Exact archive reuse rights and permitted purposes remain **unverified** pending a source-specific written determination. No inquiry was sent and no approval is implied.


## Rights inquiry status correction — 12 December 2026

This update supersedes earlier “no inquiry sent” statements in this document, which described the state before the inquiry was sent. The connected mailbox shows that on 11 December 2026 an inquiry was sent to the BTS Aviation Facts and Figures contact asking whether the exact January–May 2025 TranStats monthly archives may support publicly displayed aggregated route-month statistics, what attribution or restrictions apply, and whether the related Data.gov catalog license covers those archive files.

A mailbox search on 12 December found no response. The send record does not establish receipt, that this mailbox is the rights decision-maker, or approval. Archive-specific reuse rights and permitted purposes remain **unverified**. No public numerical results, raw archives, or operational claims are authorized by this inquiry.

## Rights inquiry follow-up status — 14 December 2026
A connected Gmail search on 14 December found no reply to the 11 December BTS inquiry. This is only an inbox observation; it does not establish receipt or a rights decision. Archive-specific reuse permission remains unverified, and no public numerical results or operational use are authorized by the inquiry.

## Route-month implementation and source-bound evidence status — 16 December 2026

The separately scoped implementation is proposed in PR #88, whose current head is `26f7132584448364eed4121afa7e9e67359e6980`. It adds a private receipt-bound CLI (`pipelines/route_month_profile.py`) and focused tests. The PR's hosted workflow run [49268830332](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/actions/runs/49268830332) completed successfully for validation, Ubuntu Python, Windows Python, and container smoke checks. This is hosted CI evidence for that PR head, not a local execution in this integration review.

A historical private run recorded on 12 December used then-head `1d568d53a9faf4035f6ea0ab73f41d06a769057b` and source blob `b43e960aec2c21d499b82cb97cb841c32c6b154c`. Its retained local evidence reported source-view/receipt consistency and aggregate partition checks; output remains in ignored local storage and is not published here. That report is historical, scoped to the earlier source revision, and does not replace verification of the current PR head or constitute a test-suite result.

PR #88 remains open and draft. The implementation is not dashboard-integrated. Archive-specific reuse permission, display-rule acceptance, and independent review remain open. No raw source archive or private numeric result is included in this document.

## Related DOT performance inventory scope — reviewed 16 December 2026

The USDOT BTS Performance inventory landing page describes its embedded views as the latest 23 months and names the Marketing Carrier On-Time Performance table beginning January 2018. It does not identify the separate retained Reporting Carrier monthly archive files for January–May 2025. This helps distinguish the cataloged dashboard resource from the files used by the local research path; it does not establish archive identity or grant reuse rights. The exact-archive rights and public-display gates remain unverified. See [BTS Performance inventory](https://data.bts.gov/stories/s/Performance/939q-bf5e/) and [Data.gov Performance record](https://catalog.data.gov/dataset/performance-321c9).
