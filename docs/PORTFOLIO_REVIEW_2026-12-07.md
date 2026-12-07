# Portfolio review — 7 December 2026

## Review identity

- Repository: [`shah-hussain-bangash/aviation-intelligence-nexus`](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus)
- Reviewed feature-branch base: `a7f0f6290d4a8aa9f12aa096967577471a4e5a60` (2026-12-07)
- Code and portfolio changes verified locally: `83548e138d63a189a28aa00db48fdba3748a917a`
- Published GitHub review branch: `portfolio/flagship-overhaul`, exact head at this review `6d0d7f60540eee21bc55b32e3027059daa1a469e` (7 December 2026). Later Phase 2 source-purpose and roadmap documentation updates are on this branch; GitHub file API commits have IDs distinct from the locally tested source commit.
- Review: [draft PR #86](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/pull/86), targeting the existing feature branch `integration/workload-review-signals`; it remains open, unmerged, and undeployed.
- Main branch observed during this review: `21c5b7c35b16ed5083bd4818924694a683d7024b`; the reviewed feature work is not in that main revision.
- Current local dashboard revision: `f08882eb204f7df1cb0c946bb7860b046e70a878`, displayed in the dashboard’s Release & recovery panel and checked in a signed-in browser on 7 December 2026 (approximately 12:55 UTC). The dashboard displayed backend connected, historical data, 2,835,101 imported flights, 14 reporting carriers, five months, operational prediction serving **Disabled**, and healthy local endpoint observations. Host checks returned HTTP 200 for `/__ain/ready` (`backend_ready: true`) and `/api/v1/auth/session`; an unauthenticated `/api/v1/research/platform-status` request returned HTTP 401 as expected. This was a local runtime spot-check, not airline or production acceptance. No containers were restarted, rebuilt, or changed; no prediction, AI task, or human review was submitted.
- Earlier local browser snapshot (7 December 2026, 12:27 UTC): `http://127.0.0.1:8090/` showed the backend connected and the same historical totals. It was a visual spot-check and did not independently reconcile the displayed counts.

The locally tested commit changes only the README and adds the draft RAG review packet. It does not change the application, data, model artifacts, credentials, or service configuration. The equivalent reviewed files are now published on the GitHub review branch; they have not been merged or deployed.

## Portfolio summary

Aviation Intelligence Nexus is an independent, local aviation research prototype. It combines historical BTS ingestion and lineage, chronological delay experiments, retrieval and optional local-model answers, a bounded research agent, and synthetic gate-optimization proposals. The README was shortened to foreground those measured work areas and link directly to evidence and limits.

It is not an Emirates or other airline system. The source data is historical U.S. domestic data. Gate scenarios are synthetic. No result establishes UAE transfer, airline operational suitability, safety acceptance, business savings, or production readiness.

## Source inspection findings

### Data science and evaluation

- `ml/experiment_v2.json`, the v2 training/evaluation code, and [`DELAY_V2.md`](DELAY_V2.md) record training on January–March 2025, selection on April, and a single May test evaluation. The report contains both prior comparisons and confusion counts. May precision is 30.22%, recall is 74.21%, with 241,732 false alerts at the demonstration threshold. The rate is explicitly unsuitable for unqualified operations.
- [`DELAY_DURATION_REGRESSION.md`](DELAY_DURATION_REGRESSION.md) preserves a distinct, failed duration-regression result and severe-delay underprediction. It is not deployed.
- [`JUNE_EVALUATION_PLAN.md`](JUNE_EVALUATION_PLAN.md) and its consumed attempt show that the single June evaluation has already been used. The previously analyzed months are not a new untouched holdout. This review did not train, retune, recalibrate, refit, or evaluate a model.
- Existing reports provide engineering metrics but do not establish point-in-time schedule availability, seasonal/prospective reliability, statistical significance, UAE transfer, or airline business value. A new comparison needs a governed objective, authorized source with availability metadata, and a fresh chronological test period.
- A 7 December review of the official [BTS database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD) and [DOT Order 1351.34](https://www.transportation.gov/sites/dot.gov/files/2023-04/Policy%20-%20Data%20Management%20-%201351.34.pdf) clarified the monthly reported-carrier scope and federal reuse-policy context. It did not resolve project-specific source-purpose or international-rights approval; see [`PHASE2_OBJECTIVE_DECISION.md`](PHASE2_OBJECTIVE_DECISION.md).

### Retrieval, generation, and agents

- `rag/service.py` combines dense and TF-IDF retrieval, returns source-line references, and can abstain when its evidence gate finds no passages. Optional generation is local Ollama. The output validator checks claim shape, citation IDs, exact quote inclusion, and whether claim numbers occur in their quote. The source explicitly says those checks do **not** prove entailment or semantic correctness.
- [`RAG_GENERATION_DIAGNOSTICS.md`](RAG_GENERATION_DIAGNOSTICS.md) describes a historical 24-case development run, 14/16 evaluable gold quotes present, two unavailable/rejected cases, and retained semantic failures. All 24 were still awaiting human semantic review. This was maintainer-observed development evidence, not an independent benchmark.
- [`GENERATION_REVIEW_PACKET_2026-12-07.md`](GENERATION_REVIEW_PACKET_2026-12-07.md) adds eight newly worded, source-bound candidate questions and a review rubric. It is explicitly draft, unexecuted, unfrozen, and pending human editorial approval. Its proposed answers are not independent gold labels.
- Agent tests and workflow documents cover permitted tools, saved checkpoints, bounded retries, source citations, owner/role checks, and failure handling. Automated fixture coverage does not establish that a real analyst finds the full journey useful. No live local-model answer or user browser journey was run in this review.

### Reproducible connected journey

The repo contains `pipelines.verify_case_journey`, which creates a new isolated state and records a versioned `report.json`. Its default mode is intentionally a deterministic fixture journey: prediction and Q&A use fixtures, and the workflow's synthetic reviews are not genuine user ratings. Existing `tests/test_case_journey.py::test_combined_api_journey_pins_history_review_and_restart` checks the connected API path, evidence snapshots, agent review, synthetic gate proposal, closing outcome, and reload.

A separate retained live-AI rehearsal from 27 November 2026, on source revision `36bc3df12c6e427053e40f05b270c8e0ba54b148`, has a completed saved self-review. I re-ran the read-only acceptance assessment against its private packet and annotations on 7 December; it returned `declared_useful_research_journey`. The unsigned self-review declares all five components evidence-checked, clear in scope and useful for research, with overall usefulness `yes`. This is reviewer self-assessment only: identity and independence are not verified, it does not qualify a browser journey, and it does not establish operational accuracy or approval. Private packet details and fingerprints remain outside Git. A sanitized result summary is in [the self-review evidence note](evidence/JOURNEY_SELF_REVIEW_SUMMARY_2026-12-07.md).

From a configured checkout, run the default fixture into a fresh private path:

```powershell
.\.venv\Scripts\python.exe -m pipelines.verify_case_journey .local\portfolio-journeys\fixture-run-001
```

For a later real local-model journey, the same CLI has explicit `--live-ai --live-rag` flags, and `--live-prediction --model-sha256 <trusted artifact hash>` for copying and running a registered historical model inside the new isolated state. Confirm those local model/artifact dependencies and choose a new output name first. The script does not query the primary database and refuses existing outputs. Even a successful run checks provenance and mechanical evidence only; it does not establish semantic quality or human usefulness. No such live journey or revision-bound screenshot was captured for this review.

### Operations research and release

- [`GATE_OPTIMIZATION.md`](GATE_OPTIMIZATION.md), `optimization/gates.py`, and `tests/test_gates.py` describe a synthetic-only mixed-integer solver, an independent feasibility checker, a greedy comparison, a 0–60 minute buffer, aircraft-size compatibility, three-second solver time limit, and explicit solver status/runtime reporting. Existing tests cover a longer buffer, no compatible gate (explicit unassignment), invalid/conflicting plans, a time-limited feasible candidate, fractional result refusal, an exhaustive small-case oracle, persistence, and viewer restrictions. Costs are invented units; the optimizer never applies an allocation.
- [`SEVEN_PHASE_DELIVERY_PLAN.md`](SEVEN_PHASE_DELIVERY_PLAN.md) still has all seven exit gates open. Foundations and local rehearsals exist, but objective/data governance, human review, external acceptance, chosen production platform, and exact-release qualification are not complete.
- The repository CI workflow is defined in `.github/workflows/checks.yml`; it runs source/Node checks, Windows/Linux Python 3.14 suites, and a Linux container smoke job. GitHub reports no workflow runs for reviewed base `a7f0f62`. Run [#259](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/actions/runs/47761644438) passed all four jobs on PR #85's original head `e255d36c26274884daeab4e6f82fb8a3ff28dd0b`; that remains historical evidence. Run [#262](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/actions/runs/47779720493) passed all four hosted jobs on PR #86 head `718636ab426ac002ae499ff2708eda9d0befa7bf`; that is also historical. The latest hosted workflow [run 47813962228](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/actions/runs/47813962228) passed all four jobs on exact PR head `6d0d7f60540eee21bc55b32e3027059daa1a469e`: validation, Python 3.14 on Ubuntu and Windows, and container smoke. The locally tested code SHA `83548e138d63a189a28aa00db48fdba3748a917a` and journey source SHA `b18566e6645abd0a506d5e7aed4c2fe303b3447b` are local commits; GitHub's file API creates different commit IDs. The application code is unchanged by the later documentation commits.

## Checks run in this review

All checks below ran from the clean isolated worktree on commit `83548e138d63a189a28aa00db48fdba3748a917a` on Windows, 7 December 2026. The source validator reports that it is an integrity/source check, not release acceptance.

| Check | Command or method | Result |
| --- | --- | --- |
| Source/integrity validation | `npm.cmd run check` | **Passed**; 678 files checked. |
| Dashboard/proxy/startup/review tests | `npm.cmd run test:web` | **Passed**; 224 passed, 0 failed. |
| Full Python suite | Python 3.14 environment: `python -m unittest discover -s tests -v`, with BLAS/OpenMP threads bounded to 2 and inherited Git config overrides cleared | **Passed**; 1,054 passed, 0 failed, 1 skipped in 443.3 seconds. The skipped symlink test reports that the OS did not allow test symlink creation. |
| Gate solver coverage | Included in the full Python suite (`tests/test_gates.py`) | **Passed**; all six gate solver tests and both API tests passed. |
| Reproducible analyst journey fixture | `python -m pipelines.verify_case_journey .local\\portfolio-journeys\\fixture-20261207` | **Passed**; 27/27 recorded checks. Six versioned case checkpoints closed with a pinned final case hash. A sanitized summary is retained in [the fixture evidence](evidence/CASE_JOURNEY_FIXTURE_2026-12-07.json). |
| Hosted CI | [Run 47813962228](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/actions/runs/47813962228) on PR #86 head `6d0d7f60540eee21bc55b32e3027059daa1a469e` | **Passed**; all four jobs (validation, Python on Ubuntu and Windows, container smoke). This was a documentation-only head; no app/data/model/deployment change. |
| Final documentation-tree source check | `npm.cmd run check` after the evidence JSON and README demo instructions were added | **Passed**; 680 files checked. |

The worktree's `.venv` was absent, so `npm.cmd test` was not invoked as one wrapper command. The equivalent source check, Node suite, and complete Python discovery were run separately; the Python interpreter was the existing project environment from the neighboring original checkout, while the current worktree was the test working directory. No project source was written to that original checkout by this review.

The analyst journey was a deterministic, in-process FastAPI fixture run on source revision `b18566e6645abd0a506d5e7aed4c2fe303b3447b`, using synthetic accounts, reviews and gate scenarios. The command created a new disposable directory in the isolated worktree. It verified role denial, CSRF, idempotent replay, evidence/report pinning, review and stale-edit behavior, private-case boundaries, dependency failure/recovery, persisted closed-case reload, and unchanged source. Prediction inference, RAG retrieval, LLM generation, worker execution and genuine human acceptance were not performed. The run emitted a Starlette deprecation warning about the `httpx` TestClient integration; it did not fail the run. This is API-level reproducibility evidence, not an authenticated browser walkthrough or a screenshot. Subsequent local commits `dc51682` and `7f8366e` contain only this evidence/documentation and the README command; a fresh `npm.cmd run check` passed on the resulting 680-file tree.

An initial Python attempt on this review also ran before the worktree was clean and inherited invalid `GIT_CONFIG_*` overrides and unrestricted OpenBLAS thread settings. It recorded failures/errors and was not accepted as verification. After committing the change and clearing those environment overrides, the clean complete run above passed. The initial failed run was not relabeled as a pass.

No Docker build, deployed dashboard request, local Ollama generation, browser screenshot, data ingestion, model experiment, or production recovery was run locally for this review. Hosted container smoke and cross-platform Python/source checks are reported separately above.

## Remaining work, ordered by dependency

| Priority / area | State | Next evidence needed | Class |
| --- | --- | --- | --- |
| 1. Phase 1 — analyst journey | A saved self-review exists for a 27 November live-AI rehearsal; the 7 December deterministic fixture passed 27/27 API-level checks. Current-revision original-user browser acceptance remains open. | Open the tested revision in the analyst's signed-in local dashboard, walk all five components, and record a current-revision assessment. Keep the prior self-review distinct; do not substitute agent-authored ratings. | Local browser verification + current-revision human review |
| 2. Phase 2 — data science | Existing historical model runs are preserved; current objective and timely source are not approved. | Agree decision user/objective and source rights, define input availability and label policy, then prepare a genuinely new chronological test period. Never retune on May or repeat the consumed June attempt. | External data/objective decision + local engineering |
| 3. Phase 3 — RAG quality | Old development suite has semantic failures; new packet is draft. | Human-edit P27–P34, freeze packet and corpus hashes, run once against the declared local model/revision, preserve unavailable outputs, then obtain independent semantic review. | Human review + local model availability |
| 4. Phase 4 — agent acceptance | Bounded agent and synthetic workflow tests exist; useful authority/scope acceptance is open. | Review a real analyst journey, interruptions, role boundaries, cited findings, and outcomes at one exact revision. Keep operational actions disabled. | Human/authority review |
| 5. Phase 5 — optimization | Synthetic feasibility/solver checks exist. | Obtain authorized representative constraints and domain review; add only evidenced constraints and compare against documented baselines. | External data/domain review + local engineering |
| 6. Phase 6 — production platform | Local identity, monitoring, container and recovery foundations exist. | Choose platform and accountable operators; implement and exercise managed identity/MFA, HTTPS, private networking, protected secrets/audit, external alerts, independent backup and key recovery. | Platform decision + production engineering |
| 7. Phase 7 — release qualification | The code commit passed local suites; no current hosted/deployed identity is established. | Push through the approved review path, obtain hosted CI on the exact commit, then qualify accessibility, representative load, security, critical journeys, monitored failure, rollback/restore, and accountable sign-off in the selected environment. | External CI + production acceptance |

### Short-term local follow-ups

1. Have a human approve or correct the draft RAG questions and expected answers before freezing any benchmark.
2. Reconciled the release-readiness page with the 30 November catalog and rechecked cited-file integrity on 7 December at the reviewed branch revision. Twenty-three rows have matching public evidence fingerprints, P24 has no evidence citation, and all 24 production gates remain open; see the [readiness recheck](reports/Release_Readiness_Verification_2026-12-07.json). This was a file-integrity recheck, not a fresh review of each requirement's implementation.
3. Capture sanitized, dated screenshots only after observing the intended journey at a known running revision. The repository's prototype screenshot is not evidence of the currently deployed build.
4. Review [draft PR #86](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/pull/86); merge and deployment remain separate decisions.

No phase is declared complete by this review. The project remains a research portfolio prototype, not a production-grade airline system.

