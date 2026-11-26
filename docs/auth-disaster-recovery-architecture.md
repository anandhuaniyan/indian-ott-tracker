# Authentication disaster-recovery architecture

22 October 2026, Asia/Singapore. **Production NO-GO. No production execution is authorized.**

## 1. Outcome and confirmed vulnerabilities

Recommend **C + D**: PostgreSQL PITR, an independently protected current recovery
checkpoint, and enforced authentication quarantine. Retain PostgreSQL as the
account/session authority. Use quarantine whenever current security history cannot
be established; do not label an older internally consistent database fully recovered.

The isolated protocol proof passed under an explicitly retained trusted-reference
assumption. Real independently durable reference storage, zero-loss WAL/fence
retention, complete application integration and production recovery operations are
NOT qualified. The reference emulator and controller run on one Docker host. They
are not independent production infrastructure. **This is not a deployment release.**

Prior confirmed vulnerabilities, reproduced in the referenced earlier reports:

- An older PostgreSQL snapshot can restore active accounts, superseded password
  verifiers, old session versions, old roles and unused password-reset tokens.
- The logout fence protects per-session denial only while its current contents
  survive. Restoring the fence and PostgreSQL together revives revoked cookies.
- A fence UUID, checksum or hash chain restored with its data proves identity or
  internal consistency, not freshness. Another table/volume on the same host does
  not create an independent trust boundary.
- A cookie-generation reset blocks old cookies but does not invalidate an older
  restored password for a new login. Signing/admin credential configuration also
  needs protected version binding.
- An application rollback that omits the admission protocol can bypass it. A
  security-fixed base image alone is insufficient: both tested images used the
  same read-only mounted QA adapter.

Sources: the final recovery report and incremental patch, fence-capacity report,
durable-revocation report and coordination record requested for this task. These
are historical/local findings; no new production inspection was performed here.

## 2. Threat model and security-transition matrix

Assume signed cookies and current password verification remain intact. The threat
is stale recovery, not a trusted publisher intentionally forging a security event.
Recovery/configuration operators must not be able to rewind the independent
reference. A compromised publisher, compromised recovery approver, stolen signing
keys, malicious code claiming the protocol, or rollback of every trusted reference
is outside the demonstrated safety contract and requires additional controls.

| Transition | Security state that must survive | Current stale-state failure | Required checkpoint coverage |
|---|---|---|---|
| User/admin logout | Per-session denial, ledger revocation | Joint PG/fence restore revives cookie | Ledger, fence, acknowledged checkpoint |
| Password change/reset | Verifier, session version, reset-token consumption | Old password/token or session version returns | Account and single-use-token state |
| Disable/delete | Active flag, identity existence/deletion intent | Account reappears as active | Account identity/status and tombstones/history |
| Session-version invalidation | User version and relevant sessions | Old cookie version matches again | Versions, session state, fresh original validation |
| Session generation | Current epoch and configuration | Old epoch/config permits old cookies | Protected config fingerprint and monotonic reference |
| Admin access revocation | Role, legacy admin credential version, session denial | Old role/credential/session restored | Roles, credential fingerprint and admin session state |
| Signing-key rotation | Current user/admin key versions | Old configuration can validate old signatures | Actual signing configuration fingerprint, external version |
| WebSocket invalidation | Every above condition plus connection lifecycle | Existing or reconnecting clients use stale state | Admission plus inbound/outbound/idle validation |
| Registration, email/recovery-address and verification changes | Identity ownership, verification and token issuance/consumption | Old address/verification/token state returns | Account identity and full token lifecycle |
| Rehash, admin bootstrap and security-policy configuration | Verifier format, privileged recipient, cookie mode, CSRF/rate policy | Old policy changes future grants or protections | Complete approved policy/build manifest and mutation hooks |

Password-reset consumption is explicitly included: restoring an unused reset
token can undo a password change even if ordinary session revocation is intact.
Clock correctness, recovery credentials, reference identity, lineage/cluster identity
and rollback-image enforcement are also trusted inputs. Secure time/skew and secret
management need operational qualification; clock-rollback testing was not done.

| Recovery scenario | Existing authentication behavior | Proposed gate with a current trusted reference | Proof coverage |
|---|---|---|---|
| PostgreSQL rollback | Account/password/version/role state can return; current fence only protects known logout SIDs | Reject mismatched checkpoint and actual state; latch quarantine | Actual older logical restores after each transition |
| Redis RDB rollback | Legacy Redis-authoritative image was vulnerable; current ledger ignores restored positive records | Redis cannot supply positive auth; original checks remain | Real RDB restart with resurrected legacy keys, revocation retained |
| Fence missing/corrupt | Missing/unreadable fence fails closed | No empty initialization; quarantine and reviewed repair | Loss/rollback here; corruption in prior recovery evidence |
| Fence rollback alone | Current PG can still deny a revoked SID, but fence freshness is not detected | Full fence digest mismatch closes admission | Older SQLite snapshot restored with current PG |
| PG and fence rollback | Revoked cookies and invalid accounts can revive | External head remains newer: no admission or stale release | Joint real restore and repeated HTTP/WS denials |
| Incomplete WAL/PITR | Required missing WAL can stop PG; intentionally earlier valid target may still contain unsafe accounts | Stay quarantined unless exact trusted state is reached | Real physical replay before/after target and missing-WAL failure |
| Before password change | Old verifier/version/token status return | No password login while stale; current state required for release | Old password denied; current password succeeds after logical recovery |
| Security-fixed image rollback | Safe only with current state/config and protocol enforcement | Same protected protocol and actual config binding required | Both pinned base images; stale configuration denied |
| Every trusted input/reference rolled back | Indistinguishable from formerly valid state | Cannot detect without another current external reference | Deliberate unsafe negative control: old cookie accepted |

An external reference is a dependency, not a name for another local file. The
last row is deliberately NOT a security pass. No system can detect that rollback
from those reverted inputs alone.

## 3. Alternatives

| Design | Guarantee and principal failure mode | Complexity and performance | Recovery time / recovery point | Existing auth and Chess |
|---|---|---|---|---|
| A: PITR/WAL alone | Restores changes only if complete history is retained and correct target chosen; cannot prove an older valid target is current | Standard PG operations; WAL storage/verification; synchronous replication adds commit latency | RTO is restore + replay; asynchronous archive has a loss window | Minimal code changes; does not solve stale target acceptance |
| B: Independent auth-security authority | Can retain account/session/key history and reject rollback if its own current head is independently protected | Largest state migration and mutation-path integration; extra reads/writes and quorum availability | Strong retention can provide zero security RPO; authority outage must deny | Requires HTTP/admin/WS integration and new capacity qualification |
| C: PITR + protected checkpoint/admission | Detects recovered state older/different from last trusted security commit; missing history stays closed | Keeps PG authority; smaller external head; synchronous retention and checkpoint protocol required | Data RPO <=15 min, preferred <=5; acknowledged auth loss budget zero | Original checks and wire formats retained; guard applies to both images |
| D: Quarantine until reconciliation | Safely denies untrusted recovered state; does not reconstruct lost credentials/history | Simplest safety fallback, potentially high human effort and downtime | RTO can be unbounded; cannot claim full recovery from missing evidence | Closes authenticated sockets and requires reconnect/possibly re-enrollment |

**Select C with D as the mandatory fallback.** A alone lacks freshness; B is a
larger identity-authority replacement than necessary. D alone can protect access
by remaining closed, but cannot promise usable, zero-loss full recovery.

PostgreSQL requires a continuous WAL sequence from the base backup to the desired
target; a logical dump is not a WAL-replay base backup. See the official
[PostgreSQL 16 PITR documentation](https://www.postgresql.org/docs/16/continuous-archiving.html).
Asynchronous log shipping has a loss window. A zero-loss recoverability design
needs qualified synchronous remote durable flush, or an equivalently durable full
security-event journal, before acknowledgement; remote write without durable flush
is insufficient. See [PostgreSQL synchronous replication](https://www.postgresql.org/docs/16/warm-standby.html#SYNCHRONOUS-REPLICATION).
SQLite FULL/WAL supplies commit synchronization, not protection against deliberately
restoring an older valid copy; see [SQLite synchronous](https://www.sqlite.org/pragma.html#pragma_synchronous).

## 4. Recommended protocol and trust contract

```mermaid
flowchart LR
  Client[HTTP and WebSocket clients] --> Gate[Recovery admission gate]
  Gate --> Ref[Protected current external reference]
  Gate --> PG[PG checkpoint and actual security state]
  Gate --> Fence[Current verified denial fence]
  Gate -->|READY and matching evidence| Core[Original auth, expiry, rate and role checks]
  Gate -->|Unverifiable or stale| Closed[Quarantine; reviewed release only]
```

1. Use an authenticated, linearizable external reference with protected identity,
   monotonic compare-and-set revisions, READY/PENDING/QUARANTINED mode, current
   security checkpoint, protected recovery-approver role and durable audit history.
2. After existing caller authorization/CSRF/rate checks, verify current head and
   actual security state; CAS into PENDING. Concurrent writers must not publish
   from a stale head.
3. Apply only the declared security transition. Verify its exact write footprint;
   do not publish an arbitrary recovered database as a fresh baseline. Commit the
   database and fence; retain required security WAL/fence evidence independently.
4. Commit checkpoint version/nonce/digest in PG, then publish the corresponding
   external head durably. Acknowledgement follows successful publication and
   required independent durability. Failures leave quarantine, not an automatic
   return to an earlier READY head. A lost response is an unknown outcome to inspect.
5. Authentication reads a live READY reference, checks primary/fsync state, cluster
   identity, PG checkpoint, actual security/configuration/fence contents, then reads
   the unchanged reference again. Original password, cookie, expiry, authorization
   and rate-limit checks still run. No positive-result cache or Redis fallback.
6. Apply the same gate inside the existing WebSocket validator, so admission,
   inbound/outbound and idle checks retain their original deadlines. Already
   authorized in-flight work cannot be atomically recalled from a network.
7. On any state/config mismatch or unverifiable recovery state, latch quarantine.
   Reopening requires the last trusted checkpoint and independently approved
   recovery evidence. Old data plus a new epoch is not credential reconciliation.

The protected reference must survive or refuse recovery after its own loss/rollback.
It cannot bootstrap from its own restored journal. Recovery must obtain a current
head from separately protected trusted storage/control. If every such reference is
lost or rolled back, deny rather than assert freshness. Initial bootstrap is a
separate reviewed cutover action; it cannot reconstruct unknown historical logout
or account-security events. No production session reset was performed here.

For fully recoverable zero-loss operation, C additionally requires independently
retained WAL/security-event contents and recoverable fence history, not just a head
hash. A digest detects missing history but cannot reconstruct it. Retain fence
backups/deltas through the trusted checkpoint, or qualify exact reconstruction from
a complete authenticated event history. Do not silently omit the fence requirement.

## 5. Proof-of-concept implementation and boundaries

All new behavior lives under `ops/auth-dr-architecture-20261022/`. No application,
game, frontend, migration, Compose or production configuration file was changed.
Two existing local API images were reused; no images were built or pushed.

- `witness.py`: separate QA HTTP service, SQLite FULL/WAL journal, CAS publication,
  process-held high-water comparison, role-separated capabilities. Restart is
  unarmed and requires the test controller's separately retained reference.
- The client pins the reference identity and protocol. Final tests used the source
  hashes in `qualified-source.json`; `scope-verification.json` checks that those
  seven files still match. Identity checking is not itself a freshness proof.
- `security_state.py`: actual PG account/token/session rows, full fence denial set,
  and actual generation/key/admin-credential configuration fingerprint. A QA-only
  checkpoint table binds version, nonce and digest; cluster identity is checked.
- `recovery_protocol.py`: bounded fail-closed gate, two reference reads, protected
  transition publication, declared write-set checks and reviewed release.
- `poc_boot.py`: read-only mounted adapter around the unchanged FastAPI app and
  original session issue/revoke/validate functions; existing socket validator runs
  the extra gate inside its unchanged validation deadline.
- `probe.py`: synthetic trusted-control mutations and real HTTP/Chess WebSocket
  probes. Password/account/role/reset changes are controller fixture operations,
  not completed integrations into every public application mutation route.
- `qa-qualified.cjs`: owner-labelled internal network, real PG/Redis, separate fence
  and witness stores, actual logical/SQLite/RDB/physical/WAL recovery and cleanup.

The adapter conservatively fingerprints full security state and serializes even
session issuance. Its full scans, additional bounded RPCs and transient global
quarantine can reject other requests or close sockets. It blocks unintegrated
mutation routes instead of allowing unjournaled success. It also blocks non-health
HTTP broadly while quarantined. These are explicit prototype availability and
integration limits, not proposed production UX or capacity claims. Scope protection
must be mapped to every real auth-bearing route before release; public OTT content
can remain available behind a correctly scoped production gate.

The original hashing parameters, rate thresholds, ledger checks and WebSocket
timeouts were not changed. No 128/32 or 256/64 qualification was repeated. Previous
capacity results do not qualify this additional protocol's cost.

## 6. Isolated test evidence

The extended runner completed **136 phase receipts**, with **249 explicit check flags** outside the all-trusted-input negative control, plus controller assertions. These counts are not production coverage claims.

| Scenario | Observed result |
|---|---|
| Logout -> older PG | Existing/new authentication quarantined; stale release refused; current state explicitly released |
| Password, disable, delete, version, role, reset consumption -> older PG | Same quarantine/release behavior for each actual restore; superseded password 401 and current password 200 after correct logical recovery |
| Admin logout + joint PG/fence rollback | Revoked state not silently accepted; stale source could not be released |
| Fence loss / same-identity older snapshot | Authentication failed closed and quarantine latched; restoring current evidence still required explicit release |
| Redis RDB | Deleted legacy allowlist keys physically reappeared; revoked user/admin cookies remained denied |
| Reference restart, rollback, paused service | Unarmed/unverifiable reference denied admission; only retained current reference reattached matching current journal |
| Interruption after DB commit / undeclared account write | No success acknowledgement; PENDING quarantine; stale publication invalidated before approved restoration |
| Generation, user/admin signing keys, admin credential configuration | Published configuration binding; stale configuration rollback denied, current configuration restored by explicit release |
| Rate limiting | Original invalid-password checks produced 401 then 429; no limits were disabled or cleared |
| Physical before-logout target, including older fence | Authentication quarantined; release refused |
| Physical through trusted logout checkpoint | Actual WAL replay verified; revoked cookie/reconnect denied; unrelated current session and Chess PING/reconnect worked on both images |
| Required WAL absent | PostgreSQL stopped; no forced promotion; authentication and release denied |
| Every trusted reference deliberately rolled back too | Old cookie accepted: explicit unsafe control, not a protection pass |

The first run found a prototype latching defect on missing fence: requests were
denied, but an exception did not change READY mode. `recovery_protocol.py` now treats
unverifiable state as a quarantine trip, and the full extended run passed. The
initial failed receipt is retained; no failed gate was relabelled as a success.

- forward: **13 passed in 4.92s**, image `sha256:fd052106a5df389d67eac40325e3239aab705848ebdc9324ec6b394af7bda31b`.
- rollback: **13 passed in 4.43s**, image `sha256:381414d9607d266f247b31ec1c070d3bc4f58d56959c54486e982a61883a005c`.

Held real Chess socket closed with policy code **1008** after **2.001 seconds** from the probe ready point, including orchestration. This is not an instantaneous post-ACK revocation guarantee.

Physical backup manifest verification took **2.655 seconds**; actual WAL replay was verified, with recorded synthetic recovery-point age **19.557 seconds**. Required segment `00000001000000000000000C` and trusted commit LSN `0/C000ED8` were checked. This is not an independently retained WAL-at-acknowledgement guarantee.

- [Final scenario evidence](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/results-qualified.json)
- [Protocol units](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/unit-results.json)
- [Initial failed receipt](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/results-initial.json)
- [Source and cleanup checks](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/scope-verification.json)

Chess coverage here is the real unchanged room transport and PING/reconnect behavior,
not a new browser/animation qualification. No Chess source was edited. The prior
browser compatibility report remains historical evidence, not a rerun in this task.

## 7. Recovery-point qualification and remaining security risks

- Enforced policy tests reject recovery points older than 900 seconds and implausible
  future timestamps. The preferred threshold is 300 seconds. Fresh synthetic restore
  intervals and the physical target above were below that preference.
- These timestamps are QA-controller attestations, not independently signed production
  backup manifests. No continuously monitored production 15-minute/five-minute RPO
  or backup retention SLA is certified.
- All acknowledged test revocations remained effective during supported restores
  while the retained reference was current. Stale/unrecoverable history remained
  quarantined instead of being declared fully recovered.
- **Production zero-loss recovery is not demonstrated.** WAL was archived after the
  test acknowledgement; the emulator is same-host SQLite plus memory and a volatile
  controller reference, not a qualified off-host monotonic durability service.
- The protected reference contains a digest, not enough payload to reconstruct all
  lost account/fence history. Missing required history can mean indefinite quarantine.
- The deliberately reverted external reference accepted stale state. Preventing that
  requires genuine independent protection and current reference provenance; no
  algorithm in the recovered set can manufacture it.
- Complete real mutation integration remains absent: registration/verification,
  public password-reset handling, administrative/batch account updates and every
  security/configuration writer must participate before production. The prototype
  refuses unintegrated mutation paths; it does not silently support them.
- The prototype config fingerprint covers generation, signing secrets, legacy
  admin verifier and fence identity. A production approved manifest must additionally
  cover privileged bootstrap identity, environment/cookie mode, allowed origins,
  rate policies and protocol/build compatibility. That broader binding was not
  qualified here. A post-login password rehash also needs protected publication.
- Publisher/control compromise is not solved by a hash. Enforce least privilege,
  event validation, immutable approved builds and recovery-role separation. The
  unwrapped parent images must not be reachable as a rollback bypass.
- Redis snapshot recovery may rewind historical rate counters. Original limits
  remain enabled and were tested, but their historical durability is not certified.
  Production recovery needs protected rate history or a conservative full-window
  hold before password admission; it must not clear counters to expedite release.
- Fresh logical import into a different PG cluster identity is intentionally not
  auto-released. Qualify explicit lineage/rebinding or use verified physical recovery.
  Time-source rollback, hardware power loss and a real multi-host quorum were not tested.

## 8. Recovery runbook — review only, not execution authority

1. Confirm accountable owner, rollback responsibility, workstream holds and explicit
   authorization. The existing coordination record remains unresolved and unchanged.
2. Obtain the current protected reference through the independent control plane.
   Quarantine authentication before storage changes, block new mutations and drain
   old API workers/sockets. Public unauthenticated content can remain available.
3. Preserve incident evidence, reference revision, cluster/timeline/LSN, backup
   manifests, WAL inventory, fence state and signing/key-version references. Never
   log bearer cookies, passwords or raw signing keys.
4. Verify a recovery point <=15 minutes old, preferably <=5, AND the complete chain
   through every acknowledged security checkpoint. Backup age alone is insufficient.
   Verify hashes, timeline ancestry and independent durable retention. Do not remove
   recovery markers or force promotion past missing WAL.
5. Restore to isolated staging first. Restore PG/fence evidence and approved current
   signing/generation configuration. Verify the actual security digest and checkpoint
   against the retained current reference; test old passwords/cookies/admin roles,
   reset-token consumption and HTTP/WS denial before acceptance.
6. For an interrupted PENDING mutation, inspect its declared event and committed
   outcome. Revoke the old publication ticket after retiring its writer. Complete
   or explicitly reconcile it; never auto-abort to an older READY security baseline.
7. If history does not match or the reference is missing/stale, remain quarantined.
   A global cookie reset cannot repair restored passwords. Any credential
   re-enrollment, account quarantine/reconciliation or new recovery epoch needs a
   separate reviewed plan; do not revive unknown deleted/disabled accounts or roles.
8. A protected recovery approver verifies current state/lineage/backup provenance,
   rate-history policy and all checks, then explicitly releases the exact trusted
   checkpoint. Recheck the reference after release and ensure every instance uses
   the same protocol and current configuration.
9. Monitor authenticated HTTP errors, old-cookie/password denial, admin authorization,
   reference revision, checkpoint mismatches, WAL/backup age and WebSocket closes/
   reconnects. Any uncertainty trips quarantine again; incident alerts contain no secrets.
10. Rollback is API-only to an approved immutable build enforcing the same gate,
    retaining current PG/fence/reference/configuration. Never use old data, old keys,
    old epochs or an unwrapped image as application rollback. A failure means
    quarantine, not downgrade to a Redis/local-only authentication fallback.

There is no automatic production execution or ready-to-run production recovery
command in this proof. Initial historical-session cutover/reset remains separately
approved in principle only and must not be executed from these QA scripts.

## 9. Required infrastructure and configuration

- An independently administered authenticated reference service with linearizable
  CAS, synchronous durable commits, non-rollbackable current-head retention,
  protected installation identity, strong recovery-reference provenance, audit
  history and availability monitoring. Same-host containers/volumes do not qualify.
- TLS/mTLS and least-privilege separate application mutation/read and recovery
  approval capabilities; secure secret/version management. The QA internal-HTTP
  capability setup is an emulator, not the production transport/security design.
- PostgreSQL physical backups plus verified continuous WAL and timeline retention;
  qualified synchronous off-host durable security writes or equivalent complete
  protected security journal before acknowledgement. No such production change
  was made or certified here.
- Qualified current fence retention/reconstruction, storage capacity and immutable
  backup/delta history. Keep missing/unverifiable storage fail-closed.
- A separately reviewed additive checkpoint/event schema and complete transaction/
  publication hooks; do not apply the QA checkpoint table as a production migration.
- Independently retained retirement history for installation, session-generation
  and signing-key identifiers; never re-admit retired values as a new checkpoint.
  The prototype binds current configuration and tests stale configuration rollback;
  it is not complete key/generation retirement management.
- Immutable forward/rollback artifacts enforcing the same protocol; ingress/network
  controls and release policy must prevent reaching an older unguarded API.
- Secure clocks, signed/provenanced backup metadata, recovery-role procedures,
  alerting and rehearsed quarantine/release operations. Capacity and availability
  qualification follow recovery correctness; no existing throughput result covers
  the full-scan/extra-RPC prototype.

## 10. Exact changed files, isolation and final decision

Application runtime, frontend/game source and existing migrations were not changed.
New/updated files in this task are this requested document and the following owned
proof/evidence directory. Detailed hashes are recorded in the inventory.

- [poc_boot.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/poc_boot.py)
- [prepare-extended.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/prepare-extended.py)
- [prepare-qualified.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/prepare-qualified.py)
- [probe.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/probe.py)
- [qa-extended.cjs](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/qa-extended.cjs)
- [qa-qualified.cjs](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/qa-qualified.cjs)
- [qa.cjs](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/qa.cjs)
- [recovery_protocol.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/recovery_protocol.py)
- [report.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/report.py)
- [run-unit.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/run-unit.py)
- [security_state.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/security_state.py)
- [storage-snapshot.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/storage-snapshot.py)
- [test_contract.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/test_contract.py)
- [verify-scope.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/verify-scope.py)
- [witness.py](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/witness.py)

[Complete changed-file inventory](C:/Users/anadh/Development/indian-ott-tracker/ops/auth-dr-architecture-20261022/changed-file-inventory.json)

Scoped checks: 4 pre-existing authentication source hashes match; 26 frozen Journey artifacts match. QA leftovers: `{'containers': [], 'volumes': [], 'networks': [], 'allClear': True}`. No production commands, writes, migrations, restarts, session reset, key rotation, configuration change, media operation, advertising activation, other-session interruption or hold removal was performed. No capacity qualification ran.

**Final decision: production NO-GO.** The isolated admission/publication protocol
demonstrates conditional safety with a retained trusted reference, actual recovery
and explicit negative controls. It does not demonstrate real independently durable
zero-loss authentication recovery. Infrastructure trust, synchronous recoverability,
complete mutation/image enforcement, operational coordination and later performance
qualification remain required. Stop after architecture/proof/reporting; production
execution remains prohibited.
