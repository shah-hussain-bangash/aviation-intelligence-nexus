# Descriptive workload analysis

`ml.workload_profile` adds source-bound descriptive daily and weekday cohorts to the retained workload data. It consumes the same verified non-admin metadata projection as the read-only API, not raw flight rows or a model. Historical and synthetic labels are retained. The complete source view is hashed and exported beside its analysis so a reviewer can reproduce the calculation without a database scan.

The eligible rate population is complete archive-subset days with a positive observed completed-departure denominator. Missing completed-flight delays make a day incomplete; an empty completed-flight denominator produces an unavailable rate, not a zero. The profile retains every date and exclusion reason, and reports each cohort's calendar days, eligible days and exclusions.

Two rates are deliberately distinct:

- **Pooled delay fraction:** eligible delayed departures divided by eligible observed completed departures. Days contribute according to flight volume.
- **Mean daily delay fraction:** arithmetic mean of eligible daily fractions. Every eligible day contributes equally.

For example, five delays among ten completed departures and nine among ninety yield a pooled fraction of `14/100 = 0.14`, while the mean daily fraction is `(0.5 + 0.1)/2 = 0.30`. Neither is interchangeable with the other. Output fractions use the 0–1 scale; no percentage is silently substituted.

All seven weekday cohorts are shown, including those without eligible observations. Highest observed delayed-count day and highest observed delay-fraction day are reported separately with their counts/denominators. Equal-valued rankings select the earlier local service date. Rankings exclude incomplete/zero-denominator days. The overall pooled rate now has an optional central 95% percentile range from 1,000 bootstrap resamples of eligible service dates (seed 42, xorshift32 stream); it is unavailable below seven eligible day clusters. Whole dates, rather than individual flights, are resampled to retain within-day grouping. The browser independently repeats the same bounded resampling calculation from the displayed daily counts before rendering the range. This describes day-cluster variation in the selected reporting subset only; it is not population coverage, a significance test, calibrated uncertainty, an anomaly classification or a forecast. Small and unequal weekday samples remain visible.

```powershell
.\.venv\Scripts\python.exe -m ml.workload_profile --state .local/REVIEWED_WORKLOAD_STATE --output .local/NEW_WORKLOAD_PROFILE
```

For an existing receipt-bound workload intake, the direct adapter below validates the exact retained `workload.json`, `receipt.json` and `calendar.json` bytes, projects the non-admin view, and writes a new profile folder. It does not open the private research database or raw archive. The input and output must remain under `.local`; output directories must not already exist.

```powershell
.\.venv\Scripts\python.exe -m ml.workload_profile --prepared-intake .local/jfk-workload-2c8540ddf044/prepared --output .local/NEW_JFK_WORKLOAD_PROFILE
```

The state must contain the previously exported workload snapshot. Output is new private `source-view.json` and `profile.json`; existing directories are refused. No original account, raw flight database, consumed evaluation, model or deployed dashboard is changed. This command supplies an analysis artifact; the dashboard presentation is described below. Original-user/deployed-browser qualification remains open.

On 1 December 2026 the direct prepared-intake command created `.local/jfk-workload-profile-cli-20261201/` from the retained January 2025 JFK intake. It recorded 31 eligible dates, a pooled delay fraction of 0.17112, and a 1,000-resample date-cluster range of 0.13944–0.20158. The browser validator accepted that saved profile and rendered the disclosure. This is a descriptive profile of the selected historical U.S. reporting subset, not a model evaluation, forecast or population-wide interval; no raw archive or research database was opened by the profile command.

Focused checks: `python -m unittest tests.test_workload_profile -v` and `node --test tests/test_workload_view.mjs`. They verify hand-calculated pooled/unweighted rates, weekday membership, incomplete/empty cohorts, invalid metadata/counts, source identity, input preservation, safe export, deterministic interval bounds, browser recomputation and tamper rejection. Actual retained-data execution is recorded separately from synthetic fixtures.

## Authenticated read-only API

`GET /api/v1/research/workload-profile` calculates this bounded monthly analysis from the same fixed saved snapshot as `/api/v1/research/workload`. It opens no flight database, writes no files and fits no model. All signed-in admin/researcher/viewer accounts receive the same non-admin analysis projection; full receipts and calendars are never included. The source-view hash binds the exact researcher projection used for computation. Retrospective scope, subset/availability basis and unqualified authority/rights flags remain explicit.

Anonymous requests return 401; query selectors return 422; absent/inconsistent metadata returns 503. The gateway permits only the exact GET route, refuses writes and does not cache responses. The existing isolated HTTP runner additionally verifies the profile for all roles, logout denial, API-outage failure and identical recovery after restart.

The existing workload dashboard card now offers on-demand rate analysis. The browser verifies the profile's source hash and cross-checks daily/cohort arithmetic and the independently repeated interval against displayed counts before showing it. It presents the two rates separately, a date-resampling range, seven weekday cohorts with sample sizes, distinct count/rate rankings and source limitations. The range is labelled descriptive and explicitly disclaims population confidence, significance and forecasting. It is unavailable below seven eligible dates. Unavailable rates remain labelled unavailable. Counts refresh, session changes and failures clear stale analysis. See [dashboard behavior and scoped browser evidence](WORKLOAD_RESEARCH_API.md). The synthetic preview evidence predates the interval UI and does not verify the new display; original-user/live-deployment qualification remains open.
