# Retrospective workload review candidates

`ml.workload_review_signals` adds an optional, source-bound descriptive screen for daily workload values. It consumes an explicitly selected `ain-workload-view-v1` JSON export and first passes it through the existing workload profile validator. It does not read the flight database, fetch or import source archives, contact an LLM, update an API state, or alter the dashboard.

For each of three measures—daily delay fraction, delayed-departure count and observed completed-departure count—the screen requires at least 20 eligible days. It calculates inclusive linearly interpolated quartiles and the Tukey 1.5×IQR fences. Incomplete days and days with no completed-flight denominator are excluded by the validated profile. If the sample is too small or its IQR is zero, that metric is reported as unavailable and produces no candidates. A result outside a fence is called a **review candidate** only. It is not an operational anomaly classification, forecast, significance test, causal explanation or recommendation.

The output binds the candidates to the exact source-view SHA-256, period, source identity and metric values. Output must be a new directory; an existing output is refused. Keep any report containing retained dataset results private unless source rights and sharing have been reviewed.

```powershell
.\.venv\Scripts\python.exe -m ml.workload_review_signals `
  --source-view .local\REVIEWED_WORKLOAD\source-view.json `
  --output .local\NEW_REVIEW_SIGNALS
```

Focused checks: `python -m unittest tests.test_workload_review_signals -v`. They cover candidate reproducibility, incomplete-day exclusion, insufficient samples, zero-IQR behavior, scope refusal and safe new-output handling. Synthetic tests do not qualify a business objective or operational use. Source rights, authoritative airport mapping, objective selection and independent review remain open; `production_ready` remains false.
