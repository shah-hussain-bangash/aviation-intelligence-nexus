# January 2025 JFK workload research verification

On 30 November 2026, the receipt-bound workload adapter was executed at source revision `2c8540ddf04483cd44044b0b64683d729c5a10f4` on the retained public January 2025 BTS reporting-carrier archive. This is an actual historical-data run in a new private research database. Earlier synthetic exercises remain synthetic. No primary application database, original delay model, consumed June attempt/evaluation or human-review record was changed. Nothing was merged or deployed.

## Source and mapping decision

The [FAA's airport search](https://www.faa.gov/air_traffic/flight_info/aeronav/digital_products/dtpp/search/results/?cycle=2508&diagrams=1&dir=asc&ident=jfk&sort=airport) identifies JFK/KJFK in New York, NY. That historical cycle provides airport identity/location evidence; it is not a January 2025 timezone certification. [IANA's regional table](https://data.iana.org/time-zones/tzdb/zone1970.tab) lists `America/New_York` for the New York principal location and Eastern region. Combining these is an **engineering research inference**, not a direct authoritative airport-to-zone assertion or independent human approval.

The private research decision records those source URLs, the inference, limited retrospective purpose, exact intake/receipt identities and observed local tzdata package version. Mapping JSON and TZif file bytes were pinned; the generated calendar and retained receipt were copied exactly into the preparation output. File identity does not authenticate a publisher or independently establish source rights. All corresponding authority/rights/operational/production flags remain false.

The selected archive is [BTS January 2025 Reporting Carrier On-Time Performance](https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip). The earlier accepted preflight receipt and archive were retained unchanged. The existing bounded importer rescanned the exact archive snapshot into an explicitly new private SQLite file and reconciled all read, unique and duplicate counts with that receipt.

## Measured result

| Measure | Result |
| --- | ---: |
| Archive rows read | 539,747 |
| Unique archive identities imported into private research state | 539,747 |
| Identical duplicate rows | 0 |
| JFK-origin reported records | 8,327 |
| Completed, non-cancelled, non-diverted JFK departures with observed departure delay | 8,164 |
| Of those, departure delay at least 15 minutes | 1,397 |
| Completed JFK records missing departure delay | 0 |
| Daily observations | 31 |
| Days complete within this selected archive subset | 31 |
| Usable historical days for the January 10 request issued before local preparation | 0 |

Every aggregate's provenance hash was checked against its exact observation and retained receipt/calendar/archive bindings. A separate streaming CSV tally, without reading SQLite, independently processed all 539,747 rows and matched every JFK daily count and missing-delay diagnostic. This is archive-subset consistency evidence, not proof that every airport operation was reported or that real-world data are error-free. The 15-minute **departure** threshold is this research target; it must not be confused with a published arrival-delay metric.

## Availability finding and next scientific decision

[BTS describes its monthly publication process](https://www.transtats.bts.gov/OT_Delay/OT_DelayCause1.asp): the consumer report appears after the reporting month, and public raw data accompany its release. The page gives approximate reporting latency, not a verified publication timestamp for these exact archive bytes. No approximate delay was substituted for historical availability.

The new preparation uses its actual local snapshot-scan observation time, rounded forward to a second. Consequently the January batch cannot supply lag-2/lag-7 outcomes to a forecast issued during that January. The existing feature builder correctly returned no usable history for that request. No retrospective forecast score or fitted model was produced from this run.

For this public dataset, the next defensible choices are retrospective analysis, or a forecasting design that uses genuinely available older reporting periods with a recorded release history. A next-day airport-workload forecast needs an appropriately timely feed. The original objective remains provisional; this finding changes its feasibility assumptions rather than closing the forecasting phase. Precise availability history, representative forecast evaluation, independent review and operational approval remain open.

## Verification and retained evidence

The preceding implementation has 31 passing focused tests and source validation for 640 files at the execution revision. This run additionally verified calendar generation, receipt reconciliation, duplicate counts, all 31 aggregate bindings, actual raw-CSV agreement, historical availability exclusion and preservation of the original model/evaluation/review artifacts. These are scoped checks, not a complete production qualification.

Private artifacts remain under `.local/jfk-workload-2c8540ddf044/`: `research-decision.json`, pinned mapping/timezone files, generated calendar evidence, and `prepared/workload.json`, receipt/calendar snapshots and the new research database. Revision-bound receipts are in the parent `outputs` directory as `AIN_JFK_Historical_Workload-2c8540ddf044.json` and `AIN_JFK_Raw_Crosscheck-2c8540ddf044.json`. Raw records, private paths/identities and artifact fingerprints are excluded from this public summary. It does not qualify a dashboard deployment or original-user browser journey.

## Later timezone-boundary review — 10 December 2026

This review occurred after the 30 November historical-data run above. It supplements the original record without rewriting its as-of-run conclusions or changing the private calendar. The cited FAA KJFK reference point fell inside the retained BTS/NTAD Eastern polygon in a local point-in-polygon check; the ArcGIS spatial query independently returned the same single Eastern feature. The prior pinned America/New_York TZif reproduced all 31 saved January calendar windows. The evidence hashes, exact method and limitations are recorded in [the Phase 2 mapping verification](PHASE2_OBJECTIVE_DECISION.md#jfk-source-backed-zone-mapping-check--10-december-2026).

The check verifies this JFK point's standard-time boundary match. It does not make the Eastern-to-IANA key a source-certified airport mapping, verify historical CFR applicability independently, provide the original FAA PDF bytes or wire-level BTS response, settle BTS flight-archive reuse rights, or add human/airline approval. The earlier run's flags remain correct for that run; no operational qualification is implied.

