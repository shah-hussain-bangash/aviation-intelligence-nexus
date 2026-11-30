# Descriptive workload analysis

`ml.workload_profile` adds source-bound descriptive daily and weekday cohorts to the retained workload data. It consumes the same verified non-admin metadata projection as the read-only API, not raw flight rows or a model. Historical and synthetic labels are retained. The complete source view is hashed and exported beside its analysis so a reviewer can reproduce the calculation without a database scan.

The eligible rate population is complete archive-subset days with a positive observed completed-departure denominator. Missing completed-flight delays make a day incomplete; an empty completed-flight denominator produces an unavailable rate, not a zero. The profile retains every date and exclusion reason, and reports each cohort's calendar days, eligible days and exclusions.

Two rates are deliberately distinct:

- **Pooled delay fraction:** eligible delayed departures divided by eligible observed completed departures. Days contribute according to flight volume.
- **Mean daily delay fraction:** arithmetic mean of eligible daily fractions. Every eligible day contributes equally.

For example, five delays among ten completed departures and nine among ninety yield a pooled fraction of `14/100 = 0.14`, while the mean daily fraction is `(0.5 + 0.1)/2 = 0.30`. Neither is interchangeable with the other. Output fractions use the 0–1 scale; no percentage is silently substituted.

All seven weekday cohorts are shown, including those without eligible observations. Highest observed delayed-count day and highest observed delay-fraction day are reported separately with their counts/denominators. Equal-valued rankings select the earlier local service date. Rankings exclude incomplete/zero-denominator days. The profile is descriptive: it does not infer why a day differs, estimate causal effects, establish significance, classify an operational anomaly or forecast future outcomes. Small and unequal weekday samples remain visible; no confidence interval or calibrated uncertainty is claimed.

```powershell
.\.venv\Scripts\python.exe -m ml.workload_profile --state .local/REVIEWED_WORKLOAD_STATE --output .local/NEW_WORKLOAD_PROFILE
```

The state must contain the previously exported workload snapshot. Output is new private `source-view.json` and `profile.json`; existing directories are refused. No original account, raw flight database, consumed evaluation, model or deployed dashboard is changed. This command supplies an analysis artifact; the dashboard presentation is described below. Original-user/deployed-browser qualification remains open.

Focused checks: `python -m unittest tests.test_workload_profile -v`. They verify hand-calculated pooled/unweighted rates, weekday membership, incomplete/empty cohorts, invalid metadata/counts, source identity, input preservation and safe export. Actual retained-data execution is recorded separately from synthetic fixtures.

## Authenticated read-only API

`GET /api/v1/research/workload-profile` calculates this bounded monthly analysis from the same fixed saved snapshot as `/api/v1/research/workload`. It opens no flight database, writes no files and fits no model. All signed-in admin/researcher/viewer accounts receive the same non-admin analysis projection; full receipts and calendars are never included. The source-view hash binds the exact researcher projection used for computation. Retrospective scope, subset/availability basis and unqualified authority/rights flags remain explicit.

Anonymous requests return 401; query selectors return 422; absent/inconsistent metadata returns 503. The gateway permits only the exact GET route, refuses writes and does not cache responses. The existing isolated HTTP runner additionally verifies the profile for all roles, logout denial, API-outage failure and identical recovery after restart.

The existing workload dashboard card now offers on-demand rate analysis. The browser verifies the profile's source hash and cross-checks daily/cohort arithmetic against displayed counts before showing it. It presents the two rates separately, seven weekday cohorts with sample sizes, distinct count/rate rankings and source limitations. Unavailable rates remain labelled unavailable. Counts refresh, session changes and failures clear stale analysis. See [dashboard behavior and scoped browser evidence](WORKLOAD_RESEARCH_API.md). The synthetic preview has desktop/mobile evidence; original-user/live-deployment qualification remains open.
