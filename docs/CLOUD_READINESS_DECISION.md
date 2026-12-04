# Cloud readiness decision record

**Status: preparation only. Provider, region, owners, workload objectives and resource approval are undecided.** The project remains local-first. This record is a decision worksheet, not permission to provision, publish, migrate or deploy. `production_ready` remains false.

## Known project constraints

- Target: a private aviation research portal, not an airline operational control system. Historical U.S. BTS records support retrospective research; invented operational scenarios must remain labelled synthetic.
- Current development and saved dashboard run locally. Current identity, SQLite state, model artifacts, local RAG and monitoring must not be assumed portable or cloud-ready.
- The project has no approved simultaneous-user, request-volume, latency, availability, recovery-time or recovery-point objectives. Local measurements do not define those commitments.
- The user asked to keep working locally while preparing for a future cloud choice. No provider, tenant/account, public domain, region, budget, domain owner, service owner or incident responder has been selected in the recorded project decision.
- The repository is public. Secrets, credentials, account data, private state, local model files, raw archives and private review packets do not belong in it.

These constraints are summarized from the current [production delivery plan](PRODUCTION_DELIVERY_PLAN.md), [foundation boundaries](FOUNDATION_BOUNDARIES.md), [remaining development phases](REMAINING_DEVELOPMENT.md) and [seven-phase programme](SEVEN_PHASE_DELIVERY_PLAN.md). Review those files for detailed implementation and verification evidence.

## Decisions still required

| Decision | Current state | Evidence needed before implementation |
| --- | --- | --- |
| Hosting provider and account/tenant | Undecided | Compare required controls, support model, regional availability, operational burden and approved cost limits. |
| Region and data-location requirements | Undecided | Confirm the intended users, data scope and any applicable residency requirements with a responsible reviewer. Do not infer a UAE hosting requirement from the project theme or job posting. |
| Audience and access boundary | Private research portal proposed; approved user list and identity owner undecided | Name the audience and accountable identity administrator; define enrollment, role assignment, removal and emergency access. |
| Workload objectives | No approved SLO, concurrency target, latency, RTO or RPO | Measure representative journeys and have a responsible owner approve measurable targets before sizing services. |
| Network and domain | No cloud endpoint or domain approved | Define private access, DNS/TLS ownership, gateway/API/database reachability and a verified certificate-renewal process. |
| Identity and MFA | Local accounts are not a managed identity design | Select an identity provider only after approval; document MFA enforcement, OIDC validation, role mapping, disablement, session revocation and migration/recovery. |
| Data and model storage | Current application stores and local artifacts are not a cloud storage design | Inventory stores and artifact formats; decide encryption, least privilege, backup coverage, restore order, integrity checks and retention. |
| Secrets and cryptographic keys | No cloud secret/key provider configured | Choose a managed identity and key/secrets service; assign access and key-recovery responsibilities without placing values in source control. |
| Monitoring and incident response | Local observer evidence only; no off-host alerts or named responders | Select alert destinations, severity routing, coverage hours, response steps and evidence-retention rules. Do not invent an owner. |
| Backup and recovery | Local isolated recovery evidence exists; independent off-site/key recovery remains open | Approve protected off-site copies, independent key recovery, restore objectives, periodic exercises and data-loss acceptance. |
| Release and risk decisions | No approved blocking threshold, exception owner or cloud release process | Define CI release gates, vulnerability exceptions, expiry/review rules and accountable acceptance before enabling enforcement. |

An empty or unresolved cell is a dependency, not an implicit approval. No named individual or organization has accepted these responsibilities in this record.

## Provider-neutral preparation sequence

1. Keep development and verification local; preserve existing accounts, data, frozen evaluations and workspaces.
2. Agree the audience, authorized data purposes, workload objectives, recovery objectives, budget boundary and responsible roles.
3. Compare candidate providers against those agreed requirements. Record sources, dates, assumptions, tradeoffs and the selected provider; do not select on branding or on a presumed regional requirement.
4. Map the existing services and data stores only after the provider and boundaries are agreed. Identify changes needed for managed identity/MFA, HTTPS/private networking, database concurrency/migrations, secrets, protected audit, external alerts and independent backup/key recovery.
5. Implement infrastructure and application changes in a separate reviewable branch. Keep credentials in approved secret services and keep live data out of CI.
6. Before any production release, qualify the exact revision in an approved environment: role boundaries, critical user journeys, migration/cutover, representative performance, failure handling, backup restore, rollback and accountable risk acceptance.
7. Keep cloud provisioning, public exposure, data migration and deployment as separately authorized actions. A passing local test or draft document is not release approval.

## Decision template

Complete this only after the responsible people have reviewed the requirements. It records decisions; it does not authorize resource creation by itself.

```text
Provider/account:
Region and rationale:
Approved audience:
Authorized data scope and purpose:
Identity/MFA owner:
Application/service owner:
Network/domain/TLS owner:
Data/backup/key-recovery owner:
Monitoring/incident responder:
User/concurrency target:
Latency/availability objective:
RTO/RPO:
Retention and deletion rule:
Budget boundary:
Security reviewer:
Release and vulnerability-exception approver:
Remaining risks and who accepts them:
Approval date and evidence:
```

Do not publish the completed template if it contains internal names, account identifiers, security contact details or other private information. No provider decision or production acceptance is recorded here.
