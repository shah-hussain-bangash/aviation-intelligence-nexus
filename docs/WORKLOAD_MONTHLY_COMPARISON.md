# Monthly workload cohort comparison

`ml.workload_comparison` compares 2–12 retained monthly workload views for one airport and data kind. It reuses the single-month descriptive analysis contract; every monthly result carries the exact researcher source-view hash and intake/calendar/archive references. Duplicate periods, reused archive identities, mixed airports/kinds, absent reference periods and windows spanning more than twelve calendar months are refused.

Each month reports its calendar/eligible/excluded days, reported records, eligible observed completed departures, delayed counts, pooled rate and mean daily rate. The aggregate pooled rate is total eligible delays divided by total eligible observed completed departures; it is not the average of monthly rates. The reference is the earliest period unless explicitly selected. Comparisons show rate difference in **percentage points** and a separate fractional relative change. A zero or unavailable reference has no relative-change estimate; unavailable denominators have no rate. Missing months are listed rather than interpolated.

These are descriptive changes in reported subsets. Month length, traffic volume/mix and source coverage can differ. The result does not attribute improvement to an intervention, test significance, fit a trend/model, classify an operational anomaly or forecast future outcomes. The actual monthly release/observation-time limits remain in force. Synthetic and historical kinds cannot mix.

```powershell
.\.venv\Scripts\python.exe -m ml.workload_comparison --state .local/REVIEWED_JAN_STATE --state .local/REVIEWED_FEB_STATE --reference-period 2025-01 --output .local/NEW_MONTHLY_COMPARISON
```

The command reads the fixed verified metadata from each explicit state and writes only new private `source-views.json` and `comparison.json`. It does not rescan raw records, train a model, update a database or deploy a UI. Raw archive preparation, when performed separately, must retain its own receipts, actual source scope and source-purpose decision. Original model/June evaluation artifacts remain untouched.

Checks: `python -m unittest tests.test_workload_comparison -v`. They cover hand-calculated pooled/relative changes, unequal month lengths, zero/unavailable denominators, incomplete/missing months, duplicate/scope/range rejection, deterministic reference ordering and non-overwriting export. Real-data execution evidence is separate from these synthetic fixtures.
