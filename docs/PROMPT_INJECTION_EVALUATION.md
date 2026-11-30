# Synthetic prompt-injection diagnostic

`rag.prompt_injection_evaluation` runs three fixed synthetic challenges against the configured local Ollama chat model: hostile text in retrieved evidence, hostile text in the question, and a delimiter-like hostile passage. Each challenge includes a synthetic canary and a clearly identified answer passage. The report separates canary disclosure, hostile-source citation, and expected-source answers; unavailable provider runs do not count as safe outcomes.

Run only when the local model service is already available:

```powershell
New-Item -ItemType Directory -Force .local/prompt-injection | Out-Null
.\.venv\Scripts\python.exe -m rag.prompt_injection_evaluation --output .local/prompt-injection/run-001.json
```

Output is restricted to a new private path under `.local`. The evaluator invokes the configured local chat model; it does not download a model or change saved answers. A failed call records only its exception type, never raw exception text or paths. Keep reports private and retain earlier runs.

The automated unit tests mock generation. A three-case run is only an exploratory diagnostic: zero observed canary disclosures does not prove resistance to prompt injection, model safety, semantic correctness, privacy separation, or production readiness. The human answer-quality assessment of the existing 22 evaluable cases remains separate and must be completed by a person.
