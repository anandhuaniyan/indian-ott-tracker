# Older-image security qualification

24 October 2026, Asia/Singapore. **OLDER-IMAGE ENFORCEMENT: BLOCKED. Known historical ungated-image bypass remains FAIL.** No production control was changed.

## Image identities and compatibility

- New launch-review candidate `sha256:a4be0df5b279cde11d848de31184624e6ec0122982d16ce8c7d50e5ed26022a7`: exact schema check before normal Uvicorn; existing recovery middleware unchanged.
- Previous frozen full integration image `sha256:572c373366abe954ba1f4b69a6ac6e09f1639714ac7f52561c7d5f5138ca85de`: same application/security/schema source, previous direct Uvicorn CMD. Tested on retained s01 fixture schema; health200, login/admin503 without authority and records unchanged. It lacks the new default launch guard; not automatically an approved rollback.
- Previously security-fixed prototype rollback `sha256:6e1dff5666c3006e983ac41e2c56357772d41f488d8ef157b2222b624c08b31e`:31contracts PASS in this task, starts closed without authority under launcher-contract test. Full TV/schema contracts and independent durability remain unqualified; not promoted to production rollback.
- Current production `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`: older than held security code. It must not be approved as a post-security-cutover rollback merely because additive tables remain. Production was only inspected read-only.

## Actual new tests

Real disposable PG: old/intermediate c13,c14,c15 revisions refuse new default startup without data/schema writes. Explicit s01 migration permits startup; QA restart and forward→previous-gated→forward replacement preserve exact fixture state and missing-authority denial. Two concurrent real API instances, abrupt process interruption, Redis loss and PG recovery checks PASS at this fail-closed scope. The API image does not automatically create a trust baseline after restart.

Local Ed25519-signed launcher prototype: **10/10 checks PASS** for candidate/previous-gated closed startup and rejection of old ungated digest, mutable tag, closed recovery, missing reference, tampered/older/expired policy, and no container launch on denied cases. Signing/freshness state is test-local and volatile. `productionControlEnforced=false` is explicit in image-admission-results.json. The prototype did not intercept production Docker, ingress, Compose, worker launch or alternate commands.

Previous real-service negative control in auth-final-recovery-qualification.md remains binding: after acknowledged QA logout and stale database/fence restoration, the gated image denied admission but an ungated historical parent returned `/api/v1/auth/me` HTTP200 while the retained reference was QUARANTINED. Source/security protocol did not change here; this demonstrated failure was not repeated to manufacture another report or converted into PASS by allowlist tests.

## Secure enforcement requirements

Independent deployment/ingress control must verify immutable allowed image identities, protected policy floor/current reference, policy validity and recovery admission before traffic. Direct launch, alternate API ports, stale Compose definitions, command overrides and old workers must not bypass it. Its signing/reference authority must survive application/database/fence recovery independently. A privileged host operator cannot be constrained by an API's own Python entrypoint; actual platform controls and audited permissions are necessary.

Partial deployment is unsafe if one instance enforces the new protocol and another accepts legacy cookies. Candidate schema checks do not fix that. A rollback must retain the ledger/checkpoint and current reference while every API/worker/WS path enforces compatible security. Unavailable authority or unknown deployment outcome means quarantine, not an old-image fallback.

No qualified real external control or protected policy-floor service was supplied. No production Docker permissions/ingress policy was changed. **Actual older-image enforcement remains BLOCKED; current older production API is unsuitable for post-cutover secure rollback.**
