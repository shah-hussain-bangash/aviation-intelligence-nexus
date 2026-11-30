# Read-only workload research API

`GET /api/v1/research/workload` returns a fixed retained workload snapshot for the database's selected state. It requires an existing authenticated session. Administrators receive the full retained receipt and calendar in `admin_evidence`; researchers and viewers receive the same daily counts, totals, availability basis and exact source-reference hashes without those full artifacts. Anonymous requests return 401. Query selectors return 422, unsupported methods are not allowed, and missing/inconsistent evidence returns 503 with a fixed error. The gateway permits only this exact GET route and rejects writes/query controls before contacting upstream.

The endpoint never opens a flight database, scans an archive, imports data, fits a model or refreshes the snapshot. Its response explicitly labels the original `data_kind`, retrospective scope, reporting-carrier archive subset and local observation-time basis. It withholds forecast-performance and production claims. Counts with missing completed-flight delay values retain incomplete coverage; all totals are observed counts, not imputed estimates. Standard API session and no-store behavior apply.

## Export into new isolated research state

```powershell
.\.venv\Scripts\python.exe -m pipelines.workload_overview --prepared .local/RETAINED_PREPARATION --workload-sha256 EXACT_WORKLOAD_FILE_SHA256 --state .local/NEW_WORKLOAD_API_STATE
```

The exporter verifies the explicit workload file pin, accepted receipt structure, literal receipt/calendar hashes, import-count reconciliation, full ordered monthly calendar, every daily source hash and matching quality diagnostics. It writes only bounded escaped JSON at `workload-dashboard/snapshot.json` in a **new** private state directory. It copies no research SQLite file or raw archive. Existing state is refused. Snapshot creation is not an application or Docker deployment.

The service loads only the fixed snapshot beside its selected database; HTTP callers cannot choose paths or source batches. No new Docker mount is introduced. A later authorized deployment must explicitly provision the reviewed metadata in its selected state; this increment does not update the live dashboard on port 8090. The dashboard screen is not implemented in this increment.

These artifacts are unsigned content-consistency evidence. An attacker able to rewrite all source claims can forge matching checksums. Mapping authority, source rights and receipt authentication remain unqualified. The metadata API links a recorded result to its declared exact intake evidence, not to a newly authenticated publisher or live inventory.

Focused checks: `python -m unittest tests.test_workload_api tests.test_workload_calendar tests.test_workload_intake tests.test_workload_backtest tests.test_workload_aggregation tests.test_workload_features -v`; gateway check: `node --test --test-name-pattern="workload proxy" tests/test_dashboard.mjs`. Fixtures use synthetic accounts and datasets. Real-count API verification, when recorded, must distinguish those historical counts from its disposable synthetic identity accounts.
