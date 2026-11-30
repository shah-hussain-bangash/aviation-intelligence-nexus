# Origin-day delay-workload preparation

This is Phase 2 preparation for the provisional objective of forecasting daily delayed-departure counts. It is a point-in-time feature builder and explicit synthetic CLI, not a fitted forecast, empirical evaluation, staffing-demand estimate or UAE operational model. The objective remains open to the user's selection.

The proposed target is the number of completed, non-diverted departures delayed at least 15 minutes, grouped by origin airport and local service date. An upstream governed adapter must establish that interpretation from flight records; this component cannot verify the counting definition from aggregate totals alone. It never opens existing flight databases, archives or model artifacts.

## Input and availability contract

Each bounded daily observation requires exactly these fields:

| Fields | Meaning |
| --- | --- |
| `data_kind`, `airport`, `service_date` | Explicit `synthetic` or `historical_us_research` scope, three-letter origin and ISO service date |
| `window_start_utc`, `window_end_utc` | Authoritatively derived UTC boundaries of that airport's service day; 23–25 hours |
| `available_at_utc` | The actual time this exact aggregate became available, no earlier than its window end |
| `completed_departures`, `delayed_departures` | Strict nonnegative integer conditional counts, delayed no greater than completed |
| `coverage_complete` | Explicit completeness acknowledgement, not inferred from zero counts |
| `source_ref`, `source_sha256` | Bounded source reference and declared lower-case SHA-256; these do not independently authenticate source rights or bytes |

UTC timestamps must be explicit `YYYY-MM-DDTHH:MM:SSZ`. The request supplies its scope, airport, target service date, target UTC start and issue timestamp, which must precede the target start. Window starts must be within one UTC calendar date of the service/target date, and the target must permit an eight-day history without date underflow. These are sanity bounds, not timezone inference. A future real adapter must derive windows from authoritative airport timezone metadata and retain genuine publication/ingestion availability. The builder validates ordering and structure; it does not prove the truth of supplied dates or availability.

Past flight dates, monthly archive membership or download time must not be substituted for operational availability. The current project has not established a governed real-time feed for this objective. Synthetic two-hour publication latency in the fixture is invented for testing and must never be assigned to historical BTS records as a factual release time.

The builder refuses unknown fields, mixed synthetic/historical scope, more than 10,000 aggregate rows, duplicate origin/day records, overlapping/reversed daily windows, invalid timestamp forms and invalid counts. Only the requested airport's prior service dates within eight days, whose complete windows and publications are available by issue time, can contribute features. Target/future labels, future publication, unclosed windows and incomplete coverage are excluded.

## Features and naive baselines

- Known target weekday and exact calendar lags 1, 2 and 7.
- Mean across the seven complete, available service days at offsets 2–8; missing any one keeps the mean missing.
- Counts at offsets 2 and 7 are retained as naive reference baselines, not evaluated forecasts.
- Missing history is `null`, never silently zero-filled or backfilled from another date. A genuinely observed zero remains zero.
- Included rows carry their declared source identity plus a computed hash of the exact aggregate input. Excluded outcome values do not enter the output or lineage.

At an issue time one hour before tomorrow's window, today's completed daily count is not available. The synthetic fixture deliberately exposes that condition: lag 1 is missing while closed days 2–8 remain usable. This avoids pretending the entire previous day was known before it ended. No imputation, target label, model fitting or accuracy score is produced.

## Explicit synthetic command

```powershell
.\.venv\Scripts\python.exe -m ml.workload_features --synthetic-fixture --output .local/NEW_WORKLOAD_CONTRACT_CHECK
```

The command writes only new private `fixture.json` and `features.json` files, refuses existing output and leaves model/evaluation/deployment flags false. The fixture uses an explicitly fictional UTC-window airport scope and nine deterministic observations; it is not big-data processing evidence. A historical library caller must first establish its source-purpose, aggregation and actual availability contract. No real-data CLI adapter exists in this increment.

Focused checks: `python -m unittest tests.test_workload_features -v`. They exercise label/availability leakage, incomplete coverage, genuine zeros, order invariance, duplicate/window/scope/count rejection and safe synthetic export.

Next: confirm the objective and authorized source, implement/review its availability-aware aggregate adapter, then freeze a forecasting protocol and baselines before fitting/evaluating on appropriate chronological data. Existing June evaluation remains consumed and unchanged; it is not re-executed or relabelled an untouched holdout. No statistical performance improvement or production acceptance follows from this preparation.

## Flight aggregation rehearsal

`pipelines.workload_aggregation` now exercises the upstream counting definition using synthetic flights only. Its pure adapter accepts bounded explicit daily windows, expected record counts and availability times. It refuses duplicate flight IDs, undeclared/out-of-window flights, overlapping windows, invalid dispositions/delays and records available after their declared aggregate. It counts observed completed, non-cancelled, non-diverted departures, with delay >=15 minutes. Missing completed-flight delay values or missing declared records make coverage incomplete; the feature builder excludes that day. A declared, complete empty day retains genuine zero counts. Disposition diagnostics can overlap when a record declares both cancellation and diversion; they are not a partition of totals.

Each aggregate hashes its canonical window declaration and exact sorted synthetic flight records. Reordering inputs preserves identity; changing the source changes the hash. This binds fixture content, not source authenticity or independent completeness. Expected counts and availability are declarations. The CLI cannot ingest real archives, infer BTS publication times or authorize source rights. A real adapter and authoritative airport/timezone/availability metadata remain open.

```powershell
.\.venv\Scripts\python.exe -m pipelines.workload_aggregation --synthetic-fixture --output .local/NEW_FLIGHT_AGGREGATION_CHECK
```

This writes 108 labelled synthetic flight records, nine daily observations, quality diagnostics and the feature handoff to a new private directory. Nothing is imported into the dashboard database; no model is fitted/evaluated. Focused checks: `python -m unittest tests.test_workload_aggregation tests.test_workload_features -v`.

## Chronological baseline rehearsal

`ml.workload_backtest` evaluates three fixed references: count two days earlier, count on the same weekday last week, and mean of closed days 2–8. It uses explicit synthetic daily aggregates only. There is no learned model, hyperparameter search, winner selection or real holdout claim. The deterministic 42-day fixture has 20 development and 14 later test requests. These names describe synthetic chronological cohorts, not untouched airline evidence. The fixture has invented UTC windows and publication latency.

All references use the same eligible rows. Incomplete history, missing/incomplete target, mismatched target window or labels not yet available at scoring are recorded as skipped. Each request's features are built independently at issue time; the scorer separately binds target and feature hashes. It reports MAE, RMSE, signed bias (`predicted - actual`) and WAPE as a fraction; zero actual totals yield null WAPE. Empty cohorts have null metrics, with requested/scored/skipped counts retained. It refuses duplicate requests, mixed real/synthetic data and absent chronological cohorts.

```powershell
.\.venv\Scripts\python.exe -m ml.workload_backtest --synthetic-fixture --output .local/NEW_BASELINE_REHEARSAL
```

The command writes a new private fixture and evaluation, never replaces existing output and never opens model/database/June evaluation files. Focused checks: `python -m unittest tests.test_workload_backtest tests.test_workload_aggregation tests.test_workload_features -v`. Real forecasting still requires agreed objective, governed input availability, a preregistered real chronological protocol, representative cohorts and uncertainty analysis; these synthetic errors are not evidence of real forecast accuracy.

## Receipt-bound historical adapter

`pipelines.workload_intake` can prepare one selected airport/month from an accepted local preflight run into a **new private research database**, using the existing bounded importer and exact archive hash. It reconciles read/unique/duplicate counts with the receipt. It never selects the application database. Synthetic rehearsals must use `--synthetic`; an explicitly selected historical run requires `--historical-research`. Scope labels are user declarations, not independent source authentication.

An external calendar JSON must match `ain-origin-calendar-v1`, the data kind, airport and receipt period. It supplies declared `source_ref`/`source_sha256` and an ordered `days` list containing every service date and its contiguous 23–25-hour UTC boundaries. The caller pins the exact calendar file. Calendar validation checks structure and content identity, not timezone authority; no authoritative real airport calendar has yet been supplied or qualified.

```powershell
.\.venv\Scripts\python.exe -m pipelines.workload_intake .local/intake/accepted/RUN_ID --calendar .local/airport-calendar.json --calendar-sha256 CALENDAR_FILE_SHA256 --historical-research --output .local/NEW_WORKLOAD_INTAKE
```

The output retains private `research.sqlite3`, exact `receipt.json`/`calendar.json` snapshots and `workload.json` with archive, receipt and calendar bindings. Availability is conservatively stamped after the local snapshot scan, rounded forward to a whole second. It is **never backdated to a flight date, archive month or unsigned receipt timestamp**. This establishes when this preparation observed the data, not when the source first published it. The local machine clock is not an independently authenticated time source. Consequently a historical request issued before this preparation receives no usable history from the new batch; the adapter does not invent operational forecast availability.

Counts cover the selected archive's reported-carrier subset, not every airport movement or staffing demand. Identical duplicate flights count once, cancelled/diverted flights are excluded, and missing completed-flight departure delays make that day incomplete. Zero rows mean an empty day in this fully read archive subset, not proof that the airport had no flights. The accepted receipt remains unsigned; source rights, calendar authority and operational coverage are unverified. No original model or consumed evaluation is opened or retrained. A failed preparation may retain its new partial private directory for inspection; it is not published into the dashboard.

Focused checks: `python -m unittest tests.test_workload_intake tests.test_workload_backtest tests.test_workload_aggregation tests.test_workload_features -v`. Current adapter execution evidence is synthetic; real archive execution waits for a reviewed airport calendar and source-purpose decision.

Subsequent execution: the [January JFK research record](JFK_WORKLOAD_RESEARCH.md) documents one actual retained public archive run, using a separately recorded engineering mapping/purpose decision. That inference remains unqualified for operational use. Its real-data counts and publication-latency finding do not change the synthetic baseline results into real forecast evidence.

## Pinned timezone calendar generation

`pipelines.workload_calendar` generates the intake calendar from an explicitly supplied mapping JSON and exact TZif binary bytes. It uses [Python's file-based ZoneInfo constructor](https://docs.python.org/3/library/zoneinfo.html#zoneinfo.ZoneInfo.from_file), avoiding implicit host timezone lookup or cache changes. [IANA maintains the timezone rules](https://www.iana.org/time-zones); those rules do not by themselves authenticate an airport-to-zone mapping.

The mapping must contain exactly `format: ain-airport-timezone-v1`, `data_kind`, `airport`, `timezone`, `source_ref` and `source_sha256`. The caller separately pins the actual mapping file and TZif file. Both scopes remain labelled; historical scope is a declaration, not approval. The generator retains exact input snapshots, `generation.json` with canonical evidence, and an intake-compatible `calendar.json`. The calendar's source hash binds that generation evidence, while the intake command pins the calendar file bytes separately.

```powershell
.\.venv\Scripts\python.exe -m pipelines.workload_calendar --mapping .local/airport-zone.json --mapping-sha256 MAPPING_FILE_SHA256 --tzif .local/zone.tzif --tzif-sha256 TZIF_FILE_SHA256 --period 2025-01 --output .local/NEW_GENERATED_CALENDAR
```

Each local midnight must round-trip uniquely through UTC. Ambiguous/nonexistent midnight, noncontiguous days and day lengths outside 23–25 hours are refused for review. Normal seasonal offset transitions produce 23/25-hour days. Inputs are bounded; TZif leap-second variants and oversized header counts are refused. Supported periods are 1900–2099. The TZif key is a declared label; a valid file and matching checksum do not prove its publisher, release version or agreement with that label. Mapping authority and TZif authentication remain false until independently reviewed. No download, flight import, machine-clock change or system timezone change is performed.

Portable tests use constructed **synthetic TZif rules**, including spring/autumn and midnight edge cases; they do not require host tzdata. Focused checks: `python -m unittest tests.test_workload_calendar tests.test_workload_intake tests.test_workload_backtest tests.test_workload_aggregation tests.test_workload_features -v`.
