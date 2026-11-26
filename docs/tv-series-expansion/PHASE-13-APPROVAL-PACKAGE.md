# Phase 13 — owner decision and separated approval package

25 October 2026, Asia/Singapore. **Architecture/approval preparation only. All five approvals below are ungranted. No production authorization is requested while mandatory gates fail.**

## One decision that unlocks the next useful phase

**Select strategy 2/hybrid D for a separately administered synthetic QA environment, subject to independent custodian/device/account ownership and a provisional low-volume infrastructure ceiling of SGD 235/month; otherwise select strategy 3 if protection must include root on the future serving host.** This is a design/QA-provisioning decision, not migration, protected-data access, runtime-edit or production permission. Confirm budget, temporary QA duration/teardown limit and custodians before any provisioning. Existing task authorization did not grant cloud purchases or supply an independent target.

## Ten decision answers

1. **Required infrastructure:** independently controlled serving host or managed platform; protected production routing/credential boundary; remote monotonic history/authority; independent retained receipts and key custody; off-host base/WAL/media backup; retained registry, fixed-spec release agent and external monitoring.
2. **Why existing host is insufficient:** root can start old containers outside the broker, read production data/secrets and change routing. Same-host rollback can reset every trusted reference. External authorization alone cannot prevent that.
3. **What may remain:** current services remain untouched during this phase; after an approved cutover, Windows may keep untrusted development and synthetic fixtures. It cannot retain production-auth origins, secret/control credentials or DB/media-writing jobs if its administrator is outside the production trust boundary.
4. **What must be separate:** authority/control signing identities, audit custody, epoch floor, production host administration, route/domain administration and restore/backup custody. Same unrestricted administrator/account recovery defeats separation.
5. **Lowest reasonable studied acceptable proposal:** strategy 2 with hybrid D, conditional on trusting a genuinely separate new-host custodian. Not a cheapest-market guarantee and not safe against that new root's compromise. Stronger host-root threat needs strategy 3 and restricted platform/ingress authority.
6. **Estimated monthly cost:** SGD 125–235 incremental infrastructure under low-volume assumptions; no labor/tax/existing savings. High validation traffic, media/WAL retention or HA changes the price. Cost model and sensitivity are in PHASE-13-COST-COMPARISON.md.
7. **Owner approvals:** architecture/threat boundary, budgets/region/retention, custodians, secure target, content/accessibility acceptance, operators/window/monitoring and separately bounded operations.
8. **Security-hold approvals:** any exact quarantined runtime adapter/key/header/protocol/deadline change; no such amendment was made or preapproved. Appending another local prototype is not a substitute for actual infrastructure tests.
9. **Production access approvals:** backup creation/read/transfer where applicable, credential/routing revocation, host/service/media relocation, WAL configuration, migration execution and deployment. These cannot be inferred from synthetic QA approval.
10. **Safe work before deployment:** independent synthetic QA provisioned under A/B approval, protocol/IAM/spec/signing implementation and actual failure-domain testing; privacy/license/manual-accessibility evidence; protected restore only after C; exact signed migration/rollback scopes and operator rehearsal. Production remains held throughout.

## A — Independent security infrastructure: approval request only

Supply designated security/audit accounts, separate custodians and secure access path; approve region/data residency, budget and retention horizon. Scope a synthetic-only authority using the existing protocol, restricted capabilities, transactional head/events and independently protected receipts/key policy. Provide current non-secret resource/policy identities and approved destructive failure tests. Application has no control/release/table-restore/epoch-switch privilege. Specify outage response, recovery operator and cross-account access audit. Do not supply secrets in chat.

Acceptance: actual independent commitments; gaps/conflicts/local DB/Redis/history restores; authority table rollback/loss; protected receipt freshness and surviving-reference checks; interrupted publication; preserved acknowledged revocations and account/password/admin/key state; fail-closed HTTP/WS. Simultaneous loss of every trusted root is not claimed safe. No blanket production infrastructure creation or runtime edit included. **Current status BLOCKED: real target/access/custody not supplied.**

Approve a bounded synthetic QA retention period before enabling immutable storage. Compliance-retained objects may remain billable and undeletable until expiry; ordinary immediate teardown cannot be promised. Specify test data, maximum objects/requests, retention expiry, billing alerts and the custodian responsible for later cleanup. No protected production records belong in this QA approval.

## B — Deployment admission architecture: separate approval request

Approve strategy 2 or 3, explicitly state whether the future serving-host root is trusted, name independent release/host/ingress/key custodians and provide a secure control device/account path. Scope actual synthetic QA controller/IAM/agent/registry setup and test direct old-host Docker/Compose bypass, route/credential exclusion, spec/digest substitution, grant replay, daemon restart, policy outage and secure rollback. Require a protected full-spec/signature/epoch policy and no app daemon/socket access.

Acceptance is denial of unauthorized production-equivalent serving/data access, not just a refused local broker call. Identify trusted platform/root breakglass scope and independent alerts. Moving production services/routes or revoking production credentials needs E and any specific change approval later. **Current status BLOCKED.**

## C — Protected-backup restore: separate approval request

Identify the exact immutable artifact/WAL/media/security manifest, trusted recovery timestamp and checksum/provenance. Name data custodian and restore/security operators; approve encrypted no-egress target/access/region/retention/disposal and explicit personal-data read/transfer/restore permission. No production media mounts or notifications/integrations. Follow the15-step PHASE-13-PROTECTED-BACKUP-PLAN.md, recording actual RPO/RTO/integrity/security receipts. Any fresh production backup or WAL/provisioning change needs separately specified authorization. **Current status BLOCKED; a safe approved target is not available.**

## D — Migration execution: separate approval request, not requested for execution now

Only after A/B/C qualify, bind current c13 schema/source/graph, admitted forward/rollback images/specs, backup/zero-loss history, single-use exclusive migration lease, migration-role permissions and named release/rollback/recovery owners. Approve exact c14→c15→s01 one-shot job, SGT window and verification/failure evidence. Retain startup read-only behavior and security/used-series tables on rollback. Neither a planning manifest nor API startup grants migration permission. **Current status BLOCKED.**

## E — Production deployment: separate future approval, not requested now

Requires all applicable A–Dsecurity/data/migration evidence, retained registry/config/client compatibility, no-loss secure rollback, measured latency/capacity/health thresholds, resolved relevant historical reset/public-edge conditions, active-match/event/conflict clearance and hold-owner acknowledgements. Bind exact service scope including any trust-boundary relocation, inherited-secret revocation and routing change; preserve every unrelated feature/data/media relationship. Sign the maintenance window and rollback deadline, operators/communication and independent journal. Public TV/ingestion activation needs its own permitted-data/rights/acceptance scope. **Current status BLOCKED; no execution authority.**

## Separate TV release checklist

**Content rights — BLOCKED:** named owner/legal decision and non-secret source agreement references for commercial TV/season/episode metadata, posters/backdrops/logo hosting/hotlinking/transforms, country/provider availability including TMDB/JustWatch where used, ingestion/caching/retention/territory/attribution/takedown obligations and anime-specific sources. API keys/public data are not licenses. Live ingestion/publication/artwork downloads stay disabled. Existing movie pipeline is not changed.

**Accessibility — BLOCKED:** actual macOS/iOS Safari and VoiceOver reviewer/device/OS/browser/AT/artifact records, keyboard focus/disclosure/season selectors, responsive320px/200%zoom, reduced motion, labels/headings and loading/error/empty/live announcements. Use the existing PHASE-9-5-APPROVAL-CHECKLIST.md; headless results do not grant manual acceptance. No qualified review supplied.

**Operations — BLOCKED:** named release, rollback, database/security recovery and monitoring owners/alternates/contacts; explicit SGT start/end and rollback buffer; Chess/Games, auth, OTT corrections, Journey, Instagram and infrastructure acknowledgements; active-event/match and competing deployment/migration clearance; independent alerts and owner-approved numeric error/latency/connection/pool/resource thresholds. Immediate stops include accepted revoked/superseded credentials, auth during unknown recovery, wrong image/schema/spec, lost trust/lease, unexpected service/data changes. Define incident communication and audit retention. No owner/window/acknowledgement was invented or booked. No other chat was messaged/interrupted.

All existing security/release holds remain. This package separates design, QA purchases, protected data, runtime changes, migrations and production execution; approval of any one does not authorize the rest.
