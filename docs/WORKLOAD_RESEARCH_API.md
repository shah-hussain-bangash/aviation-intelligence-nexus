# Read-only workload research API

`GET /api/v1/research/workload` returns a fixed retained workload snapshot for the database's selected state. It requires an existing authenticated session. Administrators receive the full retained receipt and calendar in `admin_evidence`; researchers and viewers receive the same daily counts, totals, availability basis and exact source-reference hashes without those full artifacts. Anonymous requests return 401. Query selectors return 422, unsupported methods are not allowed, and missing/inconsistent evidence returns 503 with a fixed error. The gateway permits only this exact GET route and rejects writes/query controls before contacting upstream.

The endpoint never opens a flight database, scans an archive, imports data, fits a model or refreshes the snapshot. Its response explicitly labels the original `data_kind`, retrospective scope, reporting-carrier archive subset and local observation-time basis. It withholds forecast-performance and production claims. Counts with missing completed-flight delay values retain incomplete coverage; all totals are observed counts, not imputed estimates. Standard API session and no-store behavior apply.

## Export into new isolated research state

```powershell
.\.venv\Scripts\python.exe -m pipelines.workload_overview --prepared .local/RETAINED_PREPARATION --workload-sha256 EXACT_WORKLOAD_FILE_SHA256 --state .local/NEW_WORKLOAD_API_STATE
```

The exporter verifies the explicit workload file pin, accepted receipt structure, literal receipt/calendar hashes, import-count reconciliation, full ordered monthly calendar, every daily source hash and matching quality diagnostics. It writes only bounded escaped JSON at `workload-dashboard/snapshot.json` in a **new** private state directory. It copies no research SQLite file or raw archive. Existing state is refused. Snapshot creation is not an application or Docker deployment.

The service loads only the fixed snapshot beside its selected database; HTTP callers cannot choose paths or source batches. No new Docker mount is introduced. A later authorized deployment must explicitly provision the reviewed metadata in its selected state; this increment does not update the live dashboard on port 8090.

## Dashboard card

The connected-research section now mounts **Departure delay workload** for signed-in users, with a toolbar link. It displays labelled monthly totals, daily observed-count bars, a scrollable exact-count/coverage table and source identities. Administrators can expand the full receipt/calendar; other roles cannot. Displayed JSON can be exported only after a successful load. Old results and export state are cleared before refresh, on session change/sign-out, and after failure; stale requests cannot restore a previous role's result. An unexpected admin payload received for a non-admin session is withheld entirely. Abort timers belong to their own request.

Historical and synthetic scope remain distinct. Missing completed-flight delays retain incomplete coverage and observed counts are not imputed. The card explicitly says this is not a forecast and explains source-subset and publication/observation-time limits. Keyboard-visible focus, accessible chart descriptions and exact table values accompany the visual bars. Card-local colors and type sizes remain readable within the existing theme; layout rules stack controls and KPI columns at smaller widths. Actual browser/viewport qualification must be recorded separately from source/render tests.

Rendering and mock-DOM lifecycle checks: `node --test tests/test_workload_view.mjs`. The synthetic presentation preview is separate from the original user's signed-in dashboard and does not qualify its account/browser journey. No live deployment is updated by this source change.

Earlier browser attempts were blocked by Windows `CreateProcessWithLogonW` error 32; their receipts remain historical. On 30 November the browser became available. The synthetic presentation fixture has now been checked at desktop 1280×720 and mobile 390×844: no page-level horizontal overflow, stacked mobile rate cards, an internally scrollable weekday table with keyboard focus/scroll, administrator-detail removal on role change, analysis clearing on sign-out (including a delayed response), and failed-analysis clearing while retaining counts. Desktop/mobile screenshots were retained privately and the temporary viewport override was reset. The owned preview was stopped. This qualifies only the observed synthetic UI checks; full theme/screen-reader testing, the original account's browser journey and deployment remain open.

The card now offers **Show rate analysis** after counts load. It fetches `/api/v1/research/workload-profile` on demand and verifies its SHA-256 against the displayed researcher source view (excluding only admin evidence). Daily counts, cohort denominators, rates and rankings are cross-checked; a mismatched snapshot is withheld. Pooled and mean daily rates have separate explanations, all seven weekday populations are shown, and highest count/rate days remain separate. An analysis failure leaves the recorded counts visible and marks analysis unavailable. Counts refresh/sign-out clear both analysis and its export state. Displayed JSON now uses `ain-workload-dashboard-export-v1`, retaining the workload, a matched profile or null, and explicit profile status. No raw archive/database is downloaded.

The optional **Compare retained months** control requests `GET /api/v1/research/workload-monthly-comparison`. It is authenticated, fixed-path, read-only and query-free; all three signed-in roles receive the same recomputed non-admin comparison. On every request the API revalidates each saved monthly source view and recalculates all comparison arithmetic. The browser also matches the displayed period's source-view SHA-256, source references and eligible daily counts before rendering. The view reports pooled and mean daily rates separately, calendar/excluded days, and percentage-point changes against the declared reference. It makes no trend, cause, significance or forecast claim. Missing or inconsistent comparison metadata leaves the single-month counts available.

To install prepared comparison metadata into an existing workload API state, run:

```powershell
python -m pipelines.workload_comparison_overview --comparison .local/RETAINED_MONTHLY_COMPARISON --state .local/EXISTING_WORKLOAD_API_STATE
```

The installer accepts only `source-views.json` and `comparison.json`, revalidates them, and creates the fixed `workload-dashboard/monthly-comparison.json` only if absent. It copies no archive, flight database, account database or administrator receipt; it does not start services or deploy the dashboard. Existing comparison metadata is never overwritten. The current live dashboard remains unchanged unless a later deployment is separately authorized.

These artifacts are unsigned content-consistency evidence. An attacker able to rewrite all source claims can forge matching checksums. Mapping authority, source rights and receipt authentication remain unqualified. The metadata API links a recorded result to its declared exact intake evidence, not to a newly authenticated publisher or live inventory.

## Isolated HTTP integration rehearsal

`infra.workload_http_rehearsal` runs the actual Node gateway and Uvicorn API on two reserved loopback ports, using only a fresh private metadata state and generated admin/researcher/viewer identities. It does not copy raw flights or select the live database. It verifies anonymous denial, every role's counts/evidence boundary, no-store, fixed GET/query restrictions, cookie namespace, CSRF/origin enforcement and logout. It stops only its owned API to check readiness/proxy failure while the frontend stays available, restarts that API, verifies recovery and retained counts, then stops both owned services. Occupied/invalid ports or existing output are refused; it never stops unrelated listeners.

```powershell
.\.venv\Scripts\python.exe -m infra.workload_http_rehearsal --prepared .local/RETAINED_PREPARATION --workload-sha256 EXACT_WORKLOAD_FILE_SHA256 --output .local/NEW_WORKLOAD_HTTP_CHECK
```

The default ports are 18190/18191, with private service logs and a revision/source-bound `evaluation.json`. This is explicitly plaintext loopback transport; it does not qualify HTTPS, a browser, original-user access or deployment. The module reuses only the existing HTTP client/port guard; it never runs the June evaluation/rehearsal. Workload data kind is retained separately from disposable synthetic identity accounts. Failure receipts remain failed and are not overwritten.

Focused checks: `python -m unittest tests.test_workload_api tests.test_workload_comparison_api tests.test_workload_calendar tests.test_workload_intake tests.test_workload_backtest tests.test_workload_aggregation tests.test_workload_features -v`; gateway check: `node --test --test-name-pattern="workload proxy" tests/test_dashboard.mjs`. Fixtures use synthetic accounts and datasets. Real-count API verification, when recorded, must distinguish those historical counts from its disposable synthetic identity accounts.
