# Phase 19 — Infrastructure decision and execution path

Assessment date: 26 October 2026, Asia/Singapore. Scope: read-only assessment and this document only. No infrastructure model has been selected by the owner.

**Recommendation: Path A**, because the existing threat model requires independently controlled security history, audit custody and enforceable image admission. Path A is currently **BLOCKED** by external approvals and incomplete resource scope. Path B is **FEASIBLE WITH LIMITATIONS** for local synthetic functional QA; it does not meet independent qualification requirements. Production remains **NO-GO**.

## Current evidence

Reviewed the Phase 18 blocker resolution, Phase 17 approval gate, Phase 16 final readiness, Phase 13 independent security architecture, and existing Phase 16 custodian, quotation, resource and artifact manifests. The known 27 blockers consolidate into four dependencies: accepting custodians, final resource/account scope, verified commercial evidence, and version-bound owner authorization. No new evidence resolves those dependencies.

The retained 61/61 synthetic results establish local integration behavior only. AWS interfaces and outage conditions in that suite used substitutes; those results do not establish real independent infrastructure, protected restoration or external admission. No tests were repeated for this assessment.

The three custodian acceptances, provider account identities, lease dates, retention/cleanup acceptance and owner signature remain incomplete. Provisioning and production authorization remain false. The quotation remains UNVERIFIED, with no verified aggregate. The retained technical artifact manifest SHA-256 is `08f4d6e844fa61a5bdc694894293f841021a5f42d1220e4e307d288f5d20ee9f`; it is not authorization.

## Path A — Independent infrastructure

Retain the proposed separate Linux QA host, Lambda authority, DynamoDB conditional security history, independently controlled audit receipts and external image-admission boundary. The proposed seven-day synthetic lease is not a qualification guarantee.

The exact external requirements remain:

1. An accepting infrastructure custodian, with control of the QA serving host and its ingress/credentials.
2. An accepting security-authority custodian, with separate authority policy and signing control.
3. An accepting audit custodian, controlling protected receipts and recovery references independently.
4. Confirmed provider account ownership and final host, AWS, role, network, key, immutable code/image and resource identifiers.
5. A verified all-in quote at or below **SGD235 total**, including taxes, usage, retention and cleanup.
6. Explicit start/end dates for the maximum seven-day active lease.
7. Accepted evidence retention: proposed 14 days per receipt/backup and 30 days per audit/log entry, including the tail after shutdown.
8. Named cleanup responsibility, evidence of disposal and retention of necessary keys/history until disposal is verified.
9. Separate, version-bound owner authorization for provisioning and spending.

Existing documents propose these requirements; none supplies completed acceptance of all nine. A final-day receipt may remain through day 21 and a final-day log through day 37. These costs and responsibilities cannot be omitted from the quote.

Independence is a control boundary, not a different volume or account label. An administrator retaining unrestricted access to all domains defeats it. Phase 13 explicitly trusts the new serving-host administrator; a threat model that distrusts that administrator too requires stronger independently managed ingress/platform controls. Receipt monitoring alone cannot prevent an administrator from serving an older image.

## Path B — Existing Windows/Docker infrastructure

Docker Desktop can host disposable PostgreSQL, Redis and local authority components for limited functional tests. PostgreSQL remains the session authority; Redis cannot be promoted to durable security history. Local image pins and admission tooling can exercise behavior but cannot constrain the administrator who controls Docker and the host. Docker's official [daemon security guidance](https://docs.docker.com/engine/security/) treats daemon control as privileged; container isolation is not independent administrative custody.

A read-only capacity snapshot on 26 October observed 24 host logical processors, 31.47 GiB RAM with 9.00 GiB free, and 257.20 GiB free on C:. Docker Desktop 29.9.2 had 8 CPUs and approximately 9.713 GiB memory assigned, with 21 running containers sharing the environment. Host free RAM is not additional Docker allocation. These instantaneous observations do not qualify sustained CPU, I/O, WSL storage, backup footprint or a safely reservable 8 GiB QA workload.

Windows/WSL/Docker restarts can affect all local components together. Restart resilience was not newly tested. Host-controlled PostgreSQL, Redis, local history and backups share an administrative failure domain: a simultaneous restore can erase every reference needed to detect rollback. No current evidence qualifies off-host protected backup custody or secure rollback on this path. Local capacity cannot fix that limitation.

Path B therefore requires an owner-requested formal security reassessment before any revised scope or execution. It is not an approved substitute or a waiver of existing guarantees.

## Comparison

| Criterion | Path A — Independent infrastructure | Path B — Existing Windows/Docker |
| --- | --- | --- |
| Estimated cost | Legacy SGD189.38 model is provisional, not a quote. Verified all-in total unavailable; ceiling SGD235 total. | May avoid a new cloud purchase for limited tests. Storage, electricity, administration, licensing and backup costs are unverified; not a zero-cost claim. |
| Required administrators | Three accepting custodians with genuinely separated control. | Host/Docker administrator; local role labels cannot establish independent custody. |
| Infrastructure independence | Designed for separate serving, authority and audit domains; actual separation unproved. | Shared host and administrator; independent requirement unmet. |
| Authentication-history protection | Conditional history plus protected external reference, subject to real integration and rollback tests. | Local history can roll back with the database; no surviving independent reference demonstrated. |
| Image-admission enforcement | External exclusive ingress/credential boundary required; unfinished and unqualified. | Host administrator can bypass local admission and run an older image. |
| Recovery guarantees | Potentially meets unchanged model after continuity, quarantine and reconciliation qualification; no current zero-loss claim. | Functional recovery tests possible; all-reference rollback cannot be detected without an external reference. |
| Backup qualification | Protected custody and verified restoration still BLOCKED. | Local copies do not establish independent protection; BLOCKED. |
| Operational complexity | Multiple custodians, cloud services, retention tails and cleanup. | Simpler setup, but shared-resource contention and correlated restart/recovery risk. |
| External dependencies | Custodians, accounts, resource scope, quote, lease, retention, admission and authorization. | Owner decision and security review; independent guarantees still require additional trusted controls. |
| Time to qualification | Unknown lead time plus proposed seven-day active QA; successful completion not promised. | Limited QA scope/schedule unapproved. Time alone cannot establish independence. |
| Production blockers | Independent tests, protected backup, secure rollback, migration and release approvals remain open. | Same security holds remain; local success cannot clear independent gates. |

## Owner decision and exact next actions

Both statements below are **unsigned and unapproved**.

**Decision A:** “I choose the independent infrastructure architecture and agree to pursue the required custodian, resource, quotation and spending approvals. This selection is not provisioning authorization.”

After selection: obtain the three acceptances, finalize resource/account scope, obtain one verified all-in quote and lease/retention/cleanup commitments, then seek separate version-bound provisioning authorization. Only subsequently authorized independent testing can qualify history, admission, protected recovery and rollback. Production authorization remains separate.

**Decision B:** “I request a formal reassessment of the existing infrastructure and acknowledge that it does not currently meet independent-custody requirements. This selection does not authorize weaker authentication security or production deployment.”

After selection: document the intended limited scope, capacity constraints and required security review before requesting any execution authorization. Preserve all guarantees and holds. Do not treat selection as approval to implement, repeat tests or replace independent qualification.

## Final decision record

- **PHASE 19:** COMPLETE — decision document prepared.
- **PATH A — INDEPENDENT INFRASTRUCTURE:** BLOCKED.
- **PATH B — EXISTING INFRASTRUCTURE:** FEASIBLE WITH LIMITATIONS — local synthetic functional QA only.
- **RECOMMENDED PATH:** A.
- **OWNER DECISION:** REQUIRED.
- **INDEPENDENT QUALIFICATION:** NOT COMPLETED.
- **PROTECTED BACKUP:** BLOCKED.
- **SECURE ROLLBACK:** BLOCKED.
- **MIGRATION LAUNCH:** BLOCKED.
- **PRODUCTION DEPLOYMENT:** NO-GO.
- **PRODUCTION:** UNCHANGED by this assessment; all holds preserved. No new production health or recovery qualification is claimed.
- **NEXT ACTION:** Owner selects Path A or Path B. Stop here; no further implementation phase or execution is authorized.
