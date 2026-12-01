# Aviation Intelligence Nexus

**Start here for the local research case:** Follow the [reproduction and browser evidence guide](docs/case-study/RESEARCH_CASE_EVIDENCE_PACK.md), run the [captured application revision `90bf682`](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/tree/90bf6824f99811816356eb803e72e233fb590ac5), and compare with the [screenshots from that revision](#running-portal). The guide explains how the browser harness on `main` targets the pinned application revision.

- **[Tableau dashboards and downloadable workbook](docs/tableau/README.md)** — three interactive historical flight-performance dashboards with embedded aggregate data, 16 worksheets, shared filters and reconciled totals.

A local research workspace for aviation analysts to inspect flight-data lineage, compare delay-alert thresholds, and review synthetic gate proposals.

- [75-second walkthrough](docs/case-study/assets/aviation-intelligence-nexus-walkthrough.mp4) covers the delay-alert trade-off and the recorded synthetic gate-allocation scenario.
- [One-page project summary](docs/case-study/AVIATION_INTELLIGENCE_NEXUS_SUMMARY.md) presents the measured results and one reproducible scenario.
- [Technical case study](docs/case-study/AVIATION_INTELLIGENCE_NEXUS_CASE_STUDY.md) covers the architecture, trade-offs, and reproducibility limits.
- [Data audit](docs/DATA_QUALITY_LINEAGE.md) covers 2,835,101 historical US domestic flight records.
- [Delay evaluation](docs/DELAY_V2.md) reports 30.22% precision at the demonstration threshold and about 58% of eligible May flights flagged.
- [Gate allocation example](docs/GATE_OPTIMIZATION.md) assigned 5 of 5 flights versus 4 of 5 for the greedy baseline in one synthetic scenario.

An independent aviation decision-support portfolio project combining a comprehensive dashboard prototype with an explicit implementation and acceptance roadmap.

**Current status: local research prototype with an authenticated historical-data/model panel, role-checked scenario inference, SQLite history, BTS ingestion, two measured model experiments, a synthetic gate-allocation optimizer, local document RAG and a bounded tool-calling investigation agent. The second model passed prespecified research checks; neither model is approved for operational airline serving. A local Docker release and measured restoration are implemented; managed production identity and cloud deployment remain incomplete.**

## Interactive Tableau Studio

**[Open the Tableau folder](Tableau/README.md)** · **[Download the improved workbook](Tableau/Aviation_Intelligence_Studio_Final.twbx?raw=true)**

One interactive dashboard combines six KPI cards, a ranked comparison chart, volume versus reliability, a daily trend, and a weekday/month on-time matrix. Explore airlines, origins, destinations or routes; switch between four metrics; and filter all charts by month, airline, origin and destination.

![Improved Aviation Intelligence Studio — actual Tableau screenshot](Tableau/assets/aviation-intelligence-studio.png)

Improved and checked in Tableau Desktop 2026.3 on **1 December 2026**. The embedded aggregates cover **2,835,101 historical BTS US domestic flights from January–May 2025**. January filtering returned **539,747 flights**, matching the source, and flight-volume switching updated the ranking and trend. [Guide and verification details](Tableau/README.md). Tableau saves must be committed and pushed to update GitHub.

## Tableau analysis and dashboard screenshots

**Historical US domestic flights, January–May 2025.** Report and screenshots prepared on 27 November 2026 from the published Tableau workbook, with Month, Airline and Origin set to All. These are recorded historical results, not current airline operations.

| Scheduled flights | On-time arrivals | Delayed arrivals | Cancellation rate | Mean arrival delay |
| ---: | ---: | ---: | ---: | ---: |
| 2,835,101 | 79.5% | 571,908 | 1.48% | 6.2 min |

- **May had the weakest monthly arrival performance:** 76.40% on time versus 81.21% in January; mean arrival delay rose from 3.76 to 10.19 minutes.
- **Airline results varied:** Hawaiian had the highest observed on-time rate (84.40%); PSA had the lowest (71.40%). Carrier network and schedule differences prevent a causal ranking.
- **DFW had the most origin flights in this dataset:** 127,955, with 73.48% arriving on time. The highest daily cancellation rate was 15.98% on 10 January 2025.

[Read the full analysis, monthly results and definitions](docs/tableau/ANALYSIS_REPORT.md) · [Download the Tableau workbook](docs/tableau/Aviation_Intelligence_Nexus.twbx?raw=true)

### Executive overview

![Tableau executive overview with 2,835,101 scheduled flights, 79.5% on time, daily volume and airline and airport comparisons](docs/tableau/assets/executive-overview.png)

Five weighted KPIs connect daily flight volume with monthly punctuality and reporting-carrier and major-airport comparisons.

### Airline reliability benchmark

![Tableau airline benchmark comparing flight volume, on-time percentage, cancellations and mean arrival delay](docs/tableau/assets/airline-benchmark.png)

Compare volume and reliability together: a low cancellation rate does not necessarily imply a high on-time rate.

### Network and disruption patterns

![Tableau network dashboard with weekday reliability matrix, daily cancellation trend, airport on-time rates and departure delays](docs/tableau/assets/network-trends.png)

The weekday/month matrix and daily cancellation series reveal where further investigation is useful. The charts do not establish the causes of disruptions.

## Running portal

Captured on 27 November 2026 from the running dashboard and local API at [development revision `90bf682`](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/tree/90bf6824f99811816356eb803e72e233fb590ac5). This development branch adds the versioned research-case workspace ahead of `main`. The browser used a disposable local account and database, repository-recorded historical analysis, and synthetic scenario data.

### Workspace sign-in

![Aviation Intelligence Nexus local research sign-in](docs/case-study/assets/aviation-latest-sign-in.webp)

### Command center

![Aviation Intelligence Nexus command center and workspace navigation](docs/case-study/assets/aviation-latest-command-center.webp)

The command center is the entry point to the 64 prototype workspaces. Operational cards use demonstration data. The connected research panels carry their own data and evidence labels.

### Historical data quality and lineage

![Aviation data quality panel showing historical flight coverage and recorded import checks](docs/case-study/assets/aviation-latest-data-lineage.webp)

The API served the recorded five-month BTS audit covering 2,835,101 historical US domestic records. The portal shows monthly coverage, exclusions, and reconciliation with the datasets used for research. [Data audit](docs/DATA_QUALITY_LINEAGE.md)

### Delay-alert threshold analysis

![Aviation model decision trade-off lab comparing false alerts and missed delays on recorded April validation data](docs/case-study/assets/aviation-latest-delay-tradeoff.webp)

The lab lets analysts compare missed delays, false alerts, and assumed review capacity on the recorded April validation set. Its cost and capacity inputs are hypothetical, and changing them leaves the stored model threshold unchanged. [Decision trade-offs](docs/MODEL_DECISION_TRADEOFFS.md)

### Synthetic gate allocation

![Gate allocation results showing five of five synthetic flights assigned versus four of five for the greedy baseline](docs/case-study/assets/aviation-latest-gate-proposal.webp)

The local solver assigned 5 of 5 synthetic flights versus 4 of 5 for the greedy baseline. The portal retained the resulting proposal and its research review. [Gate optimization](docs/GATE_OPTIMIZATION.md) · [Review procedure](docs/GATE_PROPOSAL_REVIEW.md)

### Versioned research case

![Aviation research case showing a synthetic saved prediction, version history and the attached gate proposal](docs/case-study/assets/aviation-latest-research-case.webp)

The development branch opened a case from a stored synthetic prediction fixture, saved an investigation note, and linked the reviewed gate proposal at version 3. This example uses a saved fixture in place of live model inference. [Research case workflow on the development branch](https://github.com/shah-hussain-bangash/aviation-intelligence-nexus/blob/90bf6824f99811816356eb803e72e233fb590ac5/docs/RESEARCH_CASE_WORKFLOW.md)

[End-to-end research case evidence pack](docs/case-study/RESEARCH_CASE_EVIDENCE_PACK.md) · [Browser verification workflow](.github/workflows/checks.yml)

## Enterprise architecture and readiness

- **[Readiness and Evidence Register (AIN-EA-12)](docs/enterprise-architecture/12-READINESS-AND-EVIDENCE-REGISTER.md)** — final document in the 12-part architecture package: all 24 open production gates, evidence validity, proposed owners, acceptance workflow and engineering priorities.

- **[Operations and Recovery Plan (AIN-EA-11)](docs/enterprise-architecture/11-OPERATIONS-AND-RECOVERY-PLAN.md)** — daily startup, monitoring, incident response, trusted backups, isolated restoration, rollback boundaries and proposed operating responsibilities.

- **[Requirements Traceability Matrix (AIN-EA-10)](docs/enterprise-architecture/10-REQUIREMENTS-TRACEABILITY-MATRIX.md)** — all 18 business and 8 quality requirements linked to source, representative tests, scoped evidence and open acceptance work.

- **[Software Engineering Handbook (AIN-EA-09)](docs/enterprise-architecture/09-SOFTWARE-ENGINEERING-HANDBOOK.md)** — setup/startup modes, modules, testing, two-computer Git workflow, dependencies and release/recovery discipline.

- **[Security and Threat Model (AIN-EA-08)](docs/enterprise-architecture/08-SECURITY-AND-THREAT-MODEL.md)** — assets, trust boundaries, 19 threats, current control limits and proposed verification/incident responsibilities.

- **[AI and Agent Architecture (AIN-EA-07)](docs/enterprise-architecture/07-AI-AND-AGENT-ARCHITECTURE.md)** — training/inference, retrieval, scoped answers, bounded tools/jobs, research review and evaluation limits.

- **[Data Architecture and Governance (AIN-EA-06)](docs/enterprise-architecture/06-DATA-ARCHITECTURE-AND-GOVERNANCE.md)** — source register, storage and field contracts, temporal lineage, access, retention, recovery and governance acceptance checks.

- **[Architecture Decision Records (AIN-EA-05)](docs/enterprise-architecture/05-ARCHITECTURE-DECISION-RECORDS.md)** — 12 retrospective implementation decisions with alternatives, consequences and pinned evidence, plus 6 proposed enterprise decisions.

- **[System Architecture Diagrams (AIN-EA-04)](docs/enterprise-architecture/04-SYSTEM-ARCHITECTURE-DIAGRAMS.md)** — seven source-linked context, component, deployment, data, prediction, investigation and recovery views.

- **[Enterprise Architecture Overview (AIN-EA-03)](docs/enterprise-architecture/03-ENTERPRISE-ARCHITECTURE-OVERVIEW.md)** — current and target business, application, data, AI, integration, security and infrastructure views, with diagrams and transition decisions.

- **[Business Requirements and Acceptance Criteria (AIN-EA-02)](docs/enterprise-architecture/02-BUSINESS-REQUIREMENTS-AND-ACCEPTANCE.md)** — research objectives, stakeholder responsibilities, 18 business requirements, 8 quality requirements and 6 acceptance journeys.

- **[Current Implementation Baseline (AIN-EA-01)](docs/enterprise-architecture/01-CURRENT-IMPLEMENTATION-BASELINE.md)** — reviewed source revision, implemented and experimental capabilities, recorded verification, deployment limits and all 24 open production gates.

## Run locally

Requirements: Node.js 24+ and Git. The current frontend has no third-party runtime dependencies.

```sh
npm run check
npm run dev
```

Open **http://127.0.0.1:8080**. Stop the local server with Ctrl+C.

For the connected API and dashboard together, use `npm run dev:all` after installing the project Python environment. `npm test` runs the complete local test suite. See [daily development](docs/DEVELOPMENT.md) for setup and GitHub checks.

You can also open `apps/web/index.html` directly. A local server gives browser storage a consistent origin.

## Included today

- Validated local monitoring with automatic stale-health expiry, invalid-timing accounting and scoped diagnostic export. See [monitoring integrity](docs/MONITORING_INTEGRITY.md).
- Separate local observer with bounded health probes, persistent endpoint incident history, expiring dashboard observations and Windows install/status/start/stop commands, including periodic recovery configuration. See [continuous local observation](docs/LOCAL_OBSERVER.md).
- Dashboard response headers cover pages, assets, health, proxied API and rejection paths with bounded browser-policy scope. See [local browser response headers](docs/LOCAL_BROWSER_SECURITY.md).
- Optional local BTS intake snapshots and checks monthly archives before import, retaining accepted/quarantined inputs and sanitized receipts with a separate read-only archive/receipt consistency verifier. The retained 2,835,101-row release was checked without primary-database access. See [local data intake](docs/LOCAL_DATA_INTAKE.md).

- Opt-in local AI review of the negative regression experiment, with three mandatory source quotations, retained full metrics and human research review. See [regression review agent](docs/DURATION_AGENT_REVIEW.md).

- Offline delay-duration regression with mean/median baselines, residual/tail diagnostics and a preserved negative research result. Duration inference is not deployed. See [duration evaluation](docs/DELAY_DURATION_REGRESSION.md).

- Full-April Model Decision Trade-off Lab: thresholds, false alerts/missed delays, hypothetical error costs, assumed review limits and scenario export. See [decision analysis](docs/MODEL_DECISION_TRADEOFFS.md).

- Optional second-account research review with explicit pending-report sharing, a reviewer inbox and transactional author/role/session checks. See [second-account review](docs/SECOND_ACCOUNT_REVIEW.md).
- Authors/admins can withdraw pending peer sharing while retaining report evidence, with exact retries and transactional review conflicts. See [sharing withdrawal](docs/SHARING_WITHDRAWAL.md).

- Explicit agent retrieval of recorded input distributions, retained metric snapshots and limitation-checked research drafts. See [distribution evidence agent](docs/DISTRIBUTION_AGENT_INTEGRATION.md).

- Recorded historical input distributions with TV/JS divergence, category shares and export across 2,208,620 eligible records. See [input comparison](docs/INPUT_DISTRIBUTIONS.md).

- Account security with private session counts/expiry and explicit self-service sign-out of other sessions. See [account security](docs/ACCOUNT_SECURITY.md).

- Searchable owner-scoped investigation archive with state filters, older pages and saved-evidence reopening. See [investigation archive](docs/INVESTIGATION_ARCHIVE.md).

- Cooperative running-investigation stop requests, preserved completed evidence and transaction-checked draft suppression. See [investigation stops](docs/COOPERATIVE_INVESTIGATION_STOP.md).

- Local Python API with liveness/readiness checks, persistent SQLite schema and truthful record counts. See [backend setup](docs/BACKEND_SETUP.md).
- Three-month BTS import (1,645,503 local records) and chronological training/validation/test dataset preparation. See [model dataset](docs/MODEL_DATASET.md).
- Trained and evaluated logistic delay baseline, artifact integrity and measured suitability review. See [model results](docs/DELAY_BASELINE.md).
- Five-month database (2,835,101 local records) and a prespecified gradient-boosting experiment trained on 1,611,046 flights. See [second experiment](docs/DELAY_V2.md).
- Connected historical research panel with actual database counts, same-period model comparison and verified backend failure/recovery states. See [dashboard setup](docs/CONNECTED_DASHBOARD.md).
- Local historical-scenario form with actual v2 model inference, strict scope checks and research-only output. See [research prediction](docs/RESEARCH_PREDICTION.md).
- Persistent local research history with model/input provenance, retry deduplication, saved-result review and JSON export. See [research history](docs/RESEARCH_HISTORY.md).
- Local password sign-in, expiring sessions and server-enforced admin/researcher/viewer roles. See [account setup and limits](docs/LOCAL_IDENTITY.md).
- Gate Allocation Lab with an actual mixed-integer solver, independent conflict checking, greedy comparison, saved proposals and JSON export. Synthetic research scenarios only. See [optimization evidence](docs/GATE_OPTIMIZATION.md).
- Local aviation research Q&A with neural embeddings, hybrid retrieval, actual Ollama generation, checked citation/quotation references and saved/exportable results across six public project documents. See [evidence studio setup and limits](docs/KNOWLEDGE_STUDIO.md).
- Local investigation agent with actual model-selected tools, read-only SQL metrics, document retrieval, optional synthetic optimization, persisted execution checkpoints and report-bound research review. See [agent evidence and limits](docs/INVESTIGATION_AGENT.md).
- Agent report quality checks with explicit evidence requirements, document scope, one bounded repair, verified source extracts and server-blocked acceptance of mechanically incomplete reports. See [measured checks and remaining semantic limits](docs/AGENT_REPORT_QUALITY.md).

- Local Docker release with loopback-only dashboard, non-root/read-only containers, trusted snapshot verification, measured restoration and controlled API outage/restart checks. See [deployment and recovery](docs/LOCAL_DEPLOYMENT_RECOVERY.md).

- Administrator service-health panel with fresh/stale component checks, bounded response metrics and locally persisted snapshots. See [local monitoring and limits](docs/LOCAL_MONITORING.md).

- Authenticated encrypted local backups with a Windows user-protected key, safe fresh-target restoration and a measured full-data drill. See [encrypted recovery and key limitations](docs/ENCRYPTED_RECOVERY.md).

- Dated release-readiness assessment for all 24 production requirements, with recorded local progress, evidence integrity, remaining work and read-only export. See [scope and acceptance boundaries](docs/RELEASE_READINESS.md).

- Saved background investigations with bounded waiting queues, owner permissions, live checkpoints, safe retry handling and queued-only cancellation. See [execution and recovery limits](docs/BACKGROUND_INVESTIGATIONS.md).

- Pinned application-image rollback controller tested on an isolated restored copy, with compatibility gates and state/prediction reconciliation. See [rollback scope and evidence](docs/LOCAL_RELEASE_ROLLBACK.md).

- Bounded anonymous HTTP latency/correctness measurements, with a repeatable container CI check. See [measured scope and limits](docs/LOCAL_HTTP_PERFORMANCE.md).

- Disposable authenticated native HTTP drill with concurrent real-model predictions, owner isolation, duplicate-race checks and session revocation. See [workflow evidence and limits](docs/AUTHENTICATED_RESEARCH_WORKLOAD.md).

- Offline route delay-pattern clustering with frozen train-only selection, seed-agreement checks and later-period route transitions. See [real-data results and limits](docs/ROUTE_SEGMENTATION.md).

- Authenticated route-pattern dashboard with period switching, aggregate group profiles, transition/coverage views and evidence export. See [dashboard behavior and validation](docs/ROUTE_PATTERNS_DASHBOARD.md).

- Read-only directional-route lookup with real historical counts, Wilson uncertainty intervals, bounded queries and aggregate export. See [route lookup behavior and measured example](docs/HISTORICAL_ROUTE_LOOKUP.md).

- Explicitly scoped route investigations with actual local-model tool selection, structured counts/intervals, review guards and an indexed source-CLI check. See [route agent evidence and limits](docs/ROUTE_AGENT_INTEGRATION.md).

- All 64 original aviation workspaces across eight departments.
- 256 function specifications and 72 acceptance requirements.
- Four connected **browser-local** case journeys with evidence notes, human review, revision history and export.
- Local record tools, fixture checks and manually advanced job rehearsals.
- An evidence-based completion report covering 24 outstanding production areas.
- Responsive UI, editable source and documented frontend checks.

The historic 320 view checks are UI evidence, not production acceptance or model-performance results. See [the completion report](docs/reports/AIN_Completion_Report.html) and [current status](docs/PROJECT_STATUS.md).

## Source layout

```text
apps/web/              Editable frontend and local completion report
scripts/               Local server, validation and sync-plan tools
docs/reports/          Completion audit, specification and check evidence
docs/images/           Sanitized prototype screenshots
docs/ROADMAP.md        Implementation priorities
docs/GITHUB_SYNC.md    Daily review and synchronization policy
.github/workflows/     Source validation on push and pull request
.vscode/               Editor tasks
```

The existing browser application is currently a single shared script. Refactor it into tested components as real services are introduced, preserving all workspaces and existing local interactions.

## Daily work and GitHub

Open this repository folder in Visual Studio Code and save your work normally. The requested Codex automation reviews this checkout daily at **20:00 Asia/Dubai**, validates eligible changes, creates a meaningful commit and pushes to this repository when it is safe to do so. It stops for conflicts, failed checks, uncertain sensitive content or changes outside the approved scope. It does not force-push or discard work.

`npm run sync:plan` shows local eligibility only; it never commits or pushes. GitHub credentials stay in the operating system's credential manager, not this repository. See [sync policy](docs/GITHUB_SYNC.md).

## First implementation milestone

Authorized historical flight data -> persistent database -> evaluated delay baseline -> versioned API -> dashboard. Build real identity and permission controls alongside the service foundation. Expand to grounded retrieval, governed agents and verified recovery optimization after the core pipeline works.

## Data and operational boundaries

The dashboard's bundled operational records are synthetic. The separate local database now contains an official BTS January 2025 import; see [data ingestion](docs/DATA_INGESTION.md). Large datasets, credentials, personal documents and local databases are excluded from Git. Source registrations do not grant data rights. A local review does not enforce authentication or authorize an airline operation.

AIN is not affiliated with Emirates, Etihad or any airline. It does not provide dispatch, air-traffic, maintenance-release or passenger-communication authority. Use a production description only after implementation and verified deployment, security, monitoring and recovery evidence.

Recorded model quality: [Model diagnostics](docs/MODEL_DIAGNOSTICS.md) exposes calibration, errors and carrier slices without retraining.

Model input reliance: [Grouped permutation evidence](docs/MODEL_INPUT_RELIANCE.md) provides a frozen April-only experiment and interactive metric exploration.

AI model review: [Recorded model-evidence investigations](docs/MODEL_AGENT_REVIEW.md) retain metrics, provenance and limitations alongside source-extract drafts for human review.

Workflow visibility: [Investigation operations](docs/AGENT_OPERATIONS.md) provides administrator-only aggregate queue observations with explicit timing and quality limits.

Proposal review: [Synthetic gate research decisions](docs/GATE_PROPOSAL_REVIEW.md) bind a review to an exact saved proposal with expiry, replay and conflict checks.

Data evidence: [Data quality and lineage](docs/DATA_QUALITY_LINEAGE.md) records full-release structural checks, exclusions and import/population reconciliation.

Release evidence: [Build-bound rollback receipts](docs/ROLLBACK_BUILD_EVIDENCE.md) distinguish the running candidate from historical drills and expose a sanitized evidence export.

Daily startup: use **Terminal > Run Task > AIN: Start saved Docker dashboard** or `npm.cmd start`, then open http://127.0.0.1:8090. See [startup and troubleshooting](docs/DAILY_STARTUP.md).

Retrieval evaluation: [Passage-level RAG diagnostics](docs/RAG_RETRIEVAL_DIAGNOSTICS.md) compare unchanged hybrid search with keyword search on 24 curated questions, retaining misses, abstention errors and availability limits.

Retrieval dashboard: [Recorded comparison and case inspection](docs/RAG_RETRIEVAL_DASHBOARD.md) adds authenticated filters, source quotations and safe JSON export without model calls.

Generated-answer evaluation: [First-run Qwen3 diagnostics](docs/RAG_GENERATION_DIAGNOSTICS.md) preserve incomplete cases and a concrete semantic citation failure; exact quotation checks do not establish answer correctness.

Experiment-scoped research candidate: [Verbatim excerpts and retained challenge failures](docs/SCOPED_RAG_CANDIDATE.md) enforce document/version separation without promoting the candidate to the dashboard.

Explicit version conflicts: [Guarded research entry point](docs/EXPLICIT_SCOPE_GUARD.md) asks for clarification before model access while preserving the original candidate and its failed relevance case.

Source-context research: [Versioned excerpt selection and bounded context](docs/SOURCE_CONTEXT_ANSWERS.md) retain a failed prompt-only run, add the missing rejection explanation and keep the unsupported-answer limitation visible.

Source coverage: [Conservative pre-generation checks](docs/SOURCE_COVERAGE_GATE.md) stop the known unsupported coefficient answer and retain a valid-paraphrase refusal as a visible limitation.

Dashboard research interface: [Scoped Answer Lab](docs/SCOPED_ANSWER_LAB.md) provides explicit experiment selection, cited excerpts, visible refusals and public JSON export without saving questions or replacing existing Q&A.

Analyst checkpoint: [Scoped-result self-review](docs/SCOPED_SELF_REVIEW.md) adds per-excerpt judgments, refusal feedback, notes and an exact-result review export with an offline consistency verifier.

Local review files: [Self-review artifact inspector](docs/REVIEW_FILE_INSPECTOR.md) reopens exported JSON, checks consistency and displays original results/notes without uploading the file or running a model query.
