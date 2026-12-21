# Aviation Intelligence Nexus

**An independent aviation research portfolio project for examining flight-data lineage, delay-model trade-offs, grounded document answers, bounded investigations, and synthetic gate-allocation proposals.**

This project uses historical U.S. Bureau of Transportation Statistics (BTS) data and synthetic operating scenarios. It is not affiliated with Emirates or another airline, and it does not make operational or safety decisions.

## What is demonstrated

- **Data science:** a documented chronological delay-classification experiment, a retained negative duration-regression experiment, and route/workload analysis. The measured delay-v2 result is research evidence only; its May threshold produces many false alerts and is not approved for operational use.
- **Generative AI and agents:** local document retrieval and optional Ollama generation with source references; a bounded, read-only research agent with saved checkpoints. Mechanical quote checks do not establish semantic correctness. Human review remains pending.
- **Operations research:** a mixed-integer optimizer and independent feasibility checker for synthetic gate scenarios, compared with a greedy baseline. No real airport allocation is performed.
- **Engineering:** a local Python API and dashboard, role-checked research workflows, reproducible ingestion/evaluation tools, and documented local recovery exercises. PR #90 adds a cross-process lock for the local database; only its primary same-process API instance performs startup recovery and runs the background worker. PR #93 adds retry of a failed terminal/requeue checkpoint before another job can be claimed, preventing a stale running row from blocking the queue. Hosted checks passed for the candidate, but these remain local single-host safeguards, not distributed coordination or production qualification.

## Evidence and limitations

- [Portfolio review and current evidence](docs/PORTFOLIO_REVIEW_2026-12-07.md) — reviewed revision, checks actually run, human-review status, and remaining gates.
- [Delay classification results](docs/DELAY_V2.md) and [duration-regression results](docs/DELAY_DURATION_REGRESSION.md) — chronological splits, metrics, preserved negative findings, and limits.
- [Draft semantic review packet](docs/GENERATION_REVIEW_PACKET_2026-12-07.md) — source-bound questions and rubric awaiting human review; no new model evaluation is claimed.
- [Grounded-answer diagnostics](docs/RAG_GENERATION_DIAGNOSTICS.md) — historical run with retained semantic failures and unavailable cases.
- [Synthetic gate optimization](docs/GATE_OPTIMIZATION.md) — solver, independent checks, measured scenario, and research-only scope.
- [Seven-phase delivery plan](docs/SEVEN_PHASE_DELIVERY_PLAN.md) — dependencies and exit evidence for research acceptance and production qualification.

The model uses historical U.S. flights, not UAE airline data. May 2025 has already been evaluated and must not be reused for tuning. The existing AI diagnostics are development evidence, not an independently reviewed benchmark. Local test success does not establish cloud security, airline fitness, production readiness, or business impact.

## Run and verify locally

Requirements: Node.js 24+, Python 3.14, and the locked Python dependencies. From the repository root:

```powershell
npm.cmd run dev:all
npm.cmd test
```

The combined launcher serves the dashboard at `http://127.0.0.1:8080` and API at `http://127.0.0.1:8002`. `npm.cmd test` runs source validation, dashboard tests, and Python tests. See [development setup and checks](docs/DEVELOPMENT.md) and [local identity](docs/LOCAL_IDENTITY.md). Do not expose the local HTTP services to a network.

To reproduce the connected research journey without touching existing service data, run the deterministic fixture into a new output directory:

```powershell
.\.venv\Scripts\python.exe -m pipelines.verify_case_journey .local\portfolio-journeys\fixture-run-001
```

The report covers the saved prediction and evidence links, case review, bounded-agent record, synthetic gate proposal and close/reload path. It uses fixture prediction and Q&A plus synthetic accounts/reviews/gates; it does not run model inference, retrieval, LLM generation, a real browser session, or human review. See the [dated run evidence](docs/evidence/CASE_JOURNEY_FIXTURE_2026-12-07.json) and [portfolio review](docs/PORTFOLIO_REVIEW_2026-12-07.md) for its exact scope and limitations.

## Technical map

| Area | Source and evidence |
| --- | --- |
| Dashboard and local gateway | `apps/web/`, `scripts/` |
| API, identity, history | `services/api/`, `tests/` |
| Data ingestion and evaluation | `pipelines/`, `ml/` |
| Retrieval and generation | `rag/` |
| Bounded investigation agent | `agents/` |
| Synthetic optimization | `optimization/` |
| Local infrastructure | `infra/`, `.github/workflows/checks.yml` |
| Design and evidence | `docs/` |

![Aviation dashboard prototype](docs/images/dashboard.jpg)

The screenshot is a prototype image, not proof of the currently running release. Check the portfolio review for revision identity and verification scope.

