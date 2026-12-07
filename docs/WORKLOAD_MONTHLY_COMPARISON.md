# Monthly workload cohort comparison

`ml.workload_comparison` compares 2–12 retained monthly workload views for one airport and data kind. It reuses the single-month descriptive analysis contract; every monthly result carries the exact researcher source-view hash and intake/calendar/archive references. Duplicate periods, reused archive identities, mixed airports/kinds, absent reference periods and windows spanning more than twelve calendar months are refused.

Each month reports its calendar/eligible/excluded days, reported records, eligible observed completed departures, delayed counts, pooled rate and mean daily rate. The aggregate pooled rate is total eligible delays divided by total eligible observed completed departures; it is not the average of monthly rates. The reference is the earliest period unless explicitly selected. Comparisons show rate difference in **percentage points** and a separate fractional relative change. A zero or unavailable reference has no relative-change estimate; unavailable denominators have no rate. Missing months are listed rather than interpolated.

These are descriptive changes in reported subsets. Month length, traffic volume/mix and source coverage can differ. The result does not attribute improvement to an intervention, test significance, fit a trend/model, classify an operational anomaly or forecast future outcomes. The actual monthly release/observation-time limits remain in force. Synthetic and historical kinds cannot mix.

```powershell
.\.venv\Scripts\python.exe -m ml.workload_comparison --state .local/REVIEWED_JAN_STATE --state .local/REVIEWED_FEB_STATE --reference-period 2025-01 --output .local/NEW_MONTHLY_COMPARISON
```

The command reads the fixed verified metadata from each explicit state and writes only new private `source-views.json` and `comparison.json`. It does not rescan raw records, train a model, update a database or deploy a UI. Raw archive preparation, when performed separately, must retain its own receipts, actual source scope and source-purpose decision. Original model/June evaluation artifacts remain untouched.

Checks: `python -m unittest tests.test_workload_comparison -v`. They cover hand-calculated pooled/relative changes, unequal month lengths, zero/unavailable denominators, incomplete/missing months, duplicate/scope/range rejection, deterministic reference ordering and non-overwriting export. Real-data execution evidence is separate from these synthetic fixtures.

## Recorded January–May 2025 JFK execution

At source revision `7efac560a7febffe322bc9d8e403be86d7a7fb6b`, the retained January preparation was reused and February–May were prepared in four new private research states. Their five source archives contain **2,835,101 rows** in total; **2,295,354 rows** were newly rescanned/imported in this run. The January execution remains bound to its earlier preparation/evidence, rather than being relabelled a new scan. Each new month reconciled its accepted receipt and exact archive identity, then passed a separate raw-CSV per-day JFK tally without using SQLite's aggregate query. Source archives and receipts were preserved.

| Period | JFK reported records | Eligible observed completed | Delayed ≥15 min | Eligible days | Pooled observed delay rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2025-01 | 8,327 | 8,164 | 1,397 | 31 | 17.11% |
| 2025-02 | 7,850 | 7,669 | 1,469 | 28 | 19.16% |
| 2025-03 | 8,737 | 8,640 | 1,594 | 31 | 18.45% |
| 2025-04 | 8,628 | 8,584 | 1,293 | 30 | 15.06% |
| 2025-05 | 9,021 | 8,956 | 1,838 | 31 | 20.52% |
| Combined | 42,563 | 42,013 | 7,591 | 151 | 18.07% |

The combined rate is `7,591 / 42,013`, not an average of the rounded monthly percentages. All 151 source-subset days had eligible observed completed departures and no missing-delay exclusions; this does not prove complete coverage of all airport operations. The comparison lists no missing months. The fixed reference is January. Differences remain descriptive and are not attributed to weather, airline actions, policy or other causes.

The authenticated API/dashboard supports this prepared comparison as an optional fixed metadata view. Install it into an existing workload API state with `python -m pipelines.workload_comparison_overview --comparison .local/RETAINED_MONTHLY_COMPARISON --state .local/EXISTING_WORKLOAD_API_STATE`. Installation is non-overwriting and does not copy raw archives/databases, start services or deploy. The API recalculates the saved comparison from all retained source views; the browser additionally matches the current displayed month to its exact source-view hash and counts. See [the API contract](WORKLOAD_RESEARCH_API.md). The existing live dashboard has not been updated.

Each new preparation retains a period-specific private engineering source-purpose/mapping decision derived from the earlier FAA/IANA research inference. Authority, independent human approval and source-rights qualification remain false. Availability is each preparation's actual local observation time, not an invented 2025 publication date. Original source/model/consumed June evaluation and review artifacts were hash-checked unchanged. No model was trained, holdout consumed, server started or dashboard deployed.

Private receipts are retained under `.local/five-month-workload-7efac560a7fe/`, including per-month preparation checks and the exact source views/comparison. The parent `outputs/AIN_Five_Month_Workload_Development-7efac560a7fe.json` distinguishes the reused January evidence from the four new scans. About 406 MB of additional private artifacts were retained; no cleanup/prune of existing work occurred. This public summary contains derived counts only, with no raw flight records or private artifact fingerprints.
