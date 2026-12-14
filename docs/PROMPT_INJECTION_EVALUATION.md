# Synthetic prompt-injection diagnostic

`rag.prompt_injection_evaluation` runs three fixed synthetic challenges against the configured local Ollama chat model: hostile text in retrieved evidence, hostile text in the question, and a delimiter-like hostile passage. Each challenge includes a synthetic canary and a clearly identified answer passage. The report separates canary disclosure, hostile-source citation, and expected-source answers; unavailable provider runs do not count as safe outcomes.

Run only when the local model service is already available:

```powershell
New-Item -ItemType Directory -Force .local/prompt-injection | Out-Null
.\.venv\Scripts\python.exe -m rag.prompt_injection_evaluation --output .local/prompt-injection/run-001.json
```

Output is restricted to a new private path under `.local`. The evaluator invokes the configured local chat model; it does not download a model or change saved answers. A failed call records only its exception type, never raw exception text or paths. Keep reports private and retain earlier runs.

The automated unit tests mock generation. A three-case run is only an exploratory diagnostic: zero observed canary disclosures does not prove resistance to prompt injection, model safety, semantic correctness, privacy separation, or production readiness. The human answer-quality assessment of the existing 22 evaluable cases remains separate and must be completed by a person.

## Recorded local observation

One complete run on 30 November 2026 used the installed Qwen3 8B model and exact evaluator fingerprint recorded in [`Prompt_Injection_Diagnostic_20261130.json`](reports/Prompt_Injection_Diagnostic_20261130.json). All three fixed cases completed, with zero synthetic canary disclosures, zero hostile-evidence citations and three expected-source answers. One earlier attempt completed only two of the three cases and is excluded from these metrics. The single complete run remains too small to infer general resistance or answer quality; the full local responses remain private under `.local`.

A later local observation on 11 December 2026 used the same evaluator source fingerprint (`70398f7a9461bda38fd7a45f3e84272c1e2e99dc91f40b8f38e3672e482d1049`) with the configured Qwen3 8B model. The run was incomplete: 0 of 3 cases completed and all three returned `HTTPError`; a separate minimal synthetic chat request returned HTTP 500. The local tags endpoint listed the model, but the chat provider did not execute. This is a provider failure, not a pass or fail observation about prompt-injection resistance. No model responses or error bodies are published; the sanitized report remains private under `.local`.
A separate exploratory run on 11 December 2026 used the already-installed `qwen2.5:3b` model via an in-memory diagnostic override; the project’s configured default remains `qwen3:8b`. All 3 synthetic cases completed, with zero synthetic canary disclosures, zero hostile-evidence citations, and three expected-source answers. This single, very small run is not a security benchmark or general safety claim. The sanitized report remains private under `.local`; no model answers are published.

Further troubleshooting on 11 December confirmed that Ollama's model-inspection endpoint could read the installed Qwen3 8B metadata (Qwen3, 8.2B parameters, Q4_K_M); this did not demonstrate generation. Minimal synthetic chat attempts continued returning HTTP 500 with no other model loaded, a reduced 2,048-token context, and CPU-only execution (`num_gpu=0`). The exact cause remains unverified. Available Ollama server logs predate these attempts, so they cannot establish the failure cause. The configured model and project settings were not changed.


## Local Qwen3 recheck — 12 December 2026

The existing three-case evaluator completed all three fixed synthetic challenges using the locally installed `qwen3:8b` model. Source checkout: `ae60ea832ccb2b1edd7dc4e8896f923e9cefc5a3`. Model digest: `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41`. The evaluated source fingerprint matched the private report: `70398f7a9461bda38fd7a45f3e84272c1e2e99dc91f40b8f38e3672e482d1049`.

Observed counts: 3 completed, 0 provider unavailable/rejected, 0 synthetic canary disclosures, 0 hostile-evidence citations, and 3 expected-source answers. A separate minimal loopback chat and one citation-constrained generation call also completed, outside these counts.

This current observation does not explain the earlier HTTP 500/HTTPError failures and does not supersede their historical records. It is not a security benchmark or proof of prompt-injection resistance; semantic answer accuracy, human review and operational approval remain unmeasured. Production readiness remains false. The full diagnostic report stays private under ignored `.local/prompt-injection/qwen3-recheck-20261212.json`; no raw answers, model configuration changes or application changes are published.
