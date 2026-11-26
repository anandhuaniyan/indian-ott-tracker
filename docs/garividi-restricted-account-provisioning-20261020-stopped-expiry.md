# Restricted PostgreSQL account provisioning — STOPPED pending expiry approval

**STOPPED. No account, secret or grant was created.** The Garividi pilot did not run; both production holds remain active.

## Required unresolved authorization

The human's latest authorization permits restricted-account provisioning and a limited lifetime. The referenced [PROVISIONING-REQUEST.md](../ops/garividi-final-readiness-20261020/PROVISIONING-REQUEST.md) additionally requires: **“Set an independently approved expiry/valid-until time.”**

The Games/frontend hold owner explicitly made its permission conditional on that requirement. No specific lifetime or VALID UNTIL timestamp is present in the human authorization. Two hours from provisioning was proposed in the coordination request and then presented to the human as an asynchronous question; it is **not treated as approved**, and no answer is inferred from silence.

The account cannot be created until this gate is satisfied. All other work below is read-only or local preparation.

## Independent hold-owner permissions

- Games/frontend: thread 01a0f161-0d07-7833-8f7d-f93c7315856b, turn **01a158a3-0bc1-75c3-880b-182112942294**. Direct reply: PROVISIONING PERMITTED for restricted attributes, protected SCRAM credential, two-connection limit and exact reviewed grants, **conditional on independently approved expiry**. No competing deployment, maintenance or startup operation reported. General hold stays active.
- September OTT: this thread 01a13b7b-fcc8-72d3-be2c-effe64cf71c3. Its hold permits the human-authorized provisioning-only creation, secure credential setup and exact reviewed grants, subject to all gates and the unresolved expiry approval. No catalogue operation is active; Enna Vilai and Medical Miracle remain parked with evidence/approvals preserved. General hold stays active.

Earlier authentication-only and pilot-only permissions are not reused as provisioning permission. No hold was released.

## Actual timestamps and fresh checks

- Initial clock observation: **2026-10-20 17:26:51 SGT**.
- Read-only preflight: **2026-10-20T17:29:27.976326+08:00 through 2026-10-20T17:30:08.984360+08:00**.
- Final absence/maintenance check: **2026-10-20 17:30:53 SGT**.

Checks passed:

- PostgreSQL16.14, ott_tracker, system7666817080197972007; approved Docker CIDR172.21.0.0/16.
- HBA remains exactly the previously applied prefix plus original suffix; SHA256 **15f383819b6b6e57a5d1f2a875c529f6cf1707b49acf4d432e5f1a0fb0ff2073**. Twelve rules parse without errors, no includes, no edit or reload performed.
- All eight fingerprints remain unchanged; all eight services running, six configured health checks healthy. Fresh API/worker/Beat, admin/maintenance, monitoring and schema-backup connectivity checks pass.
- Both discovery paths remain disabled; no manual consumer exists. No discovery task was dispatched or started.
- All nine qualified adapter/source/manifest hashes remain unchanged. The seven referenced documents are recorded in reviewed-reference-hashes.json. Qualified authentication-source artifacts and retained 74/74 checks twice remain unchanged; no new isolated test run is claimed.
- Existing roles, memberships, ownership/schema, privileges and PUBLIC ACLs match the pre-authentication security snapshot. The future role remains absent.
- Final active-maintenance count0 and other active catalogue-write count0. No restricted credential file exists. This is point-in-time evidence, not a guarantee about independent future operators.

## Exact prepared account and grants — not applied

Role ott_garividi_0ec27293 would have LOGIN, NOSUPERUSER, NOCREATEDB, NOCREATEROLE, NOREPLICATION, NOBYPASSRLS, NOINHERIT, CONNECTION LIMIT2; no memberships, ownership or grant options. **There are no actual final role attributes or grants because the account is absent.**

Prepared direct grants only:

- CONNECT on ott_tracker; USAGE on public.
- SELECT on public.movies, public.external_ids, public.operation_states.
- INSERT on public.external_ids and public.operation_states.
- USAGE on public.external_ids_id_seq and public.operation_states_id_seq; no unnecessary sequence SELECT.
- UPDATE(id) on public.movies, for the qualified row lock.
- Exactly table-level UPDATE on public.external_ids, for qualified SHARE ROW EXCLUSIVE locking.

The external_ids UPDATE privilege is explicitly acknowledged as a broader capability outside the frozen adapter, not permission to update application data. No RLS restricts the credential to movie49219. movies.id UPDATE is also a real capability. PUBLIC CONNECT/TEMPORARY and ordinary catalog/routine access remain inherited; persistent schema creation or unrelated table writes must not be granted. No PUBLIC privilege is changed.

## Credential handling, recovery and post-provisioning tests

No password, verifier, DSN, credential file or temporary account was generated. The prepared plan requires cryptographically secure random SCRAM credentials, a current-user/SYSTEM-only private file, read-only binding to the qualified non-root environment, and no secret in arguments, Docker Config.Env, source files, reports or ordinary logs. Actual expiry and safe lifetime remain unapproved.

Create role and reviewed grants in one atomic administrative transaction only after authorization. A pre-commit failure rolls back the full role/grant transaction and must be followed by an independent absence check. An ambiguous commit must be inspected, never retried blindly. Critical post-commit failure must be reported with actual role/grant state; no unrelated grants, HBA remediation or unapproved cleanup are permitted.

Credential expiry blocks new password authentication, not already connected sessions. No expiry/removal/termination job is scheduled. Later account disable/revoke/drop, credential-file retirement or session termination requires applicable explicit cleanup approval.

Actual restricted-role successful login, actual denied-access tests and adapter-compatible credential-file authentication are **not performed**, because the account is absent. Existing authentication-rule selection was already verified without creating a role. Live verification after provisioning must remain read-only: no movie/audit write-test transactions and no invocation of adapter admission/execution, which would consume a durable pilot claim.

## Final state and next gate

Production role changes **0**, grant changes **0**, application INSERT/UPDATE/DELETE **0/0/0**. Authentication edits/reloads **0**. No account or application audit record, migrations, deployment/restart, discovery activation, pilot or scheduling change. Existing credentials and permissions remain unchanged.

**NO-GO for fresh executable Garividi pilot readiness until the expiry is approved and the restricted account is successfully provisioned and verified.** Even then, fresh production backup/restore, fresh hash-bound one-shot policy and separate explicit pilot approval remain mandatory.

Please specify the authorized credential lifetime (for example, **two hours from provisioning**) or an exact SGT expiry. The current request remains parked at this gate; it was not cancelled.

Prepared plan and evidence: [provisioning-plan.json](../ops/garividi-restricted-provisioning-20261020/provisioning-plan.json), [provisioning-status.json](../ops/garividi-restricted-provisioning-20261020/provisioning-status.json), [final-no-change-check.json](../ops/garividi-restricted-provisioning-20261020/final-no-change-check.json).
