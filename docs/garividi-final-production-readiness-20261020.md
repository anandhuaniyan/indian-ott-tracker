# Garividi final production readiness — NO-GO

Readiness inspection October20,2026, approximately12:13–12:25SGT. Preparation only; no production pilot executed.

**NO-GO: no suitable restricted production login exists.** The only login is ott_user, a superuser with CREATEDB, CREATEROLE, REPLICATION and BYPASSRLS. It has unrestricted writes on all88 public tables and schema CREATE. The qualified adapter rejects these role flags. No admin credential was substituted for a pilot credential.

The backup/restore, target, hold and service checks passed. A complete executable final policy cannot truthfully name a verified restricted account, so a separately hashed **BLOCKED review draft** is provided instead. Separate provisioning authorization is required before final policy completion; separate exact-policy execution approval will still be required afterward.

## Production baseline and operations

Compose project indian-ott-tracker; database ott_tracker; PostgreSQL16.14; Alembic revision c13a2026dream. All eight full container/image/configuration fingerprints match the successful worker baseline, both before and after backup restoration. Six configured health checks are healthy; tunnel and Discord run without configured health checks. No service restart, replacement, build or configuration change occurred.

- indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562` — running, healthy, restarts 0.
- indian-ott-tracker-frontend-1: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c` — running, healthy, restarts 0.
- indian-ott-tracker-worker-1: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` — running, healthy, restarts 0.
- indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192` — running, healthy, restarts 0.
- indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20` — running, healthy, restarts 0.
- indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2` — running, healthy, restarts 0.
- indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339` — running, no configured health check, restarts 0.
- discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea` — running, no configured health check, restarts 0.

The worker remains the already deployed approved image. Registry and schedule hashes match. Both new discovery paths remain disabled, manual registration/consumer absent. Latest Celery active/reserved/ETA-scheduled counts0; celery and manual queue backlogs0; unacknowledged hash/index0. Read-only DB activity/lock checks found no active catalogue write or conflicting target-table lock at their checkpoints. This is point-in-time evidence, not a guarantee about future scheduled work. No production job was dispatched/interrupted. Normal enrichment and other schedules were preserved.

No browser movie-detail/Dream Cast request or write-prone search route was used. This report does not claim new browser feature qualification.

## Hold-owner permissions

Both owners freshly confirmed PILOT PERMITTED for operation0ec27293-cf07-4abf-8cb9-b93adfdf3b53 and this exact future atomic exception: movie49219,te,tt37645628, one identity plus one success-audit insert, no updates/deletes. Both general holds remain active. Neither reports active/queued/planned competing operations.

- Games/frontend turn01a15783-cd15-7ab1-810a-85cf70d2b541.
- September OTT turn01a15783-da86-7f63-abd9-343cb7ba1699; Enna Vilai/Medical Miracle remain parked and preserved.

These confirmations are not execution approval and do not authorize role provisioning. A provisioning exception must be coordinated separately. No hold was released.

## Target and independent evidence

Movie49219 exists as Garividi Lakshmi, TMDB1555847, original language te, original title గరివిడి లక్ష్మి. No external identity exists for the target. Case/whitespace-normalized ownership query finds no owner of tt37645628; TMDB1555847 has sole local owner49219.

Fresh official TMDB detail and appended external_ids both return tt37645628; the official IMDb-source reverse lookup returns only1555847. The independently retrieved [IMDb primary title/search record](https://www.imdb.com/title/tt37645628/) corroborates title, Telugu, Gowri Naidu Jammu and Kayal Anandhi. Search retrieval is a cached primary-source result, not a claim of fresh direct title-page HTTP200. No date/rating/poster/credits/OTT value was imported from these sources.

All target fields and eight relationship hashes match the earlier qualification snapshot. Preserved current target relationships include19 credits,3 movie images,1 rating and1 release-date row. Existing OTT evidence/availability remain untouched; no OTT data is invented. Fresh closing checks repeat the same ownership/identity result after backup.

Evidence packet: garividi-evidence.json; SHA256 `88c9212729bb455afc7c2e3280c83160e940c4f527a000adc56b2b04633c1dc6`. Its conservative observation time is12:21:11SGT and its adapter freshness limit ends12:51:11SGT. **It cannot be reused for the proposed14:00 window.** Capture new evidence after provisioning; this will change the final policy hash and require independent approval. No verification timestamp was advanced merely by repackaging old provider data.

## Production security review

Exactly one login role exists: ott_user. No restricted login, role membership path or corresponding restricted credential is available. The recorded memberships are only PostgreSQL predefined monitor-role relationships, not an application login. Effective table/column privileges, schema/database grants, sequences and membership graph were inspected using SELECT-only catalogs; no password hashes, connection passwords or environment dumps were requested or stored.

PUBLIC has CONNECT/TEMPORARY on the database and USAGE on public, with no public relation grants or schema CREATE. PUBLIC routine-execution inventory was recorded. Only plpgsql1.0 and pg_trgm1.6 extensions are installed. No non-system security-definer routine, non-internal user trigger, RLS policy or enabled row-security flag was found. Internal FK triggers are recorded. Routine/trigger definitions are represented by metadata/hashes, not potentially sensitive function bodies.

The two identity unique constraints are present: (movie_id,provider) and (provider,external_id), plus the movie FK. Audit names are protected by unique index ix_operation_states_name; this is a unique index rather than a pg_constraint entry. The audit primary key is present. Production has87 application tables plus alembic_version, exactly explaining the88 hashed tables; no extra application-table mismatch exists against the qualified fixture.

### Residual external_ids UPDATE privilege

The qualified core uses SHARE ROW EXCLUSIVE NOWAIT to protect normalized ownership against legacy concurrent writers. [PostgreSQL16 LOCK documentation](https://www.postgresql.org/docs/16/sql-lock.html) requires an appropriate table-level privilege for this lock: INSERT alone permits only ROW EXCLUSIVE or weaker; UPDATE permits the required mode. Column UPDATE(id) on movies is also needed for its row lock. No lock or privilege guard was weakened here.

A dedicated role would therefore need the currently qualified grant set documented in PROVISIONING-REQUEST.md: SELECT on three tables, INSERT on the identity/audit tables, required sequence access, movies.id update-for-lock privilege and external_ids table UPDATE. It must have no broader ownership/memberships/admin flags/other table writes. The SQL firewall denies actual UPDATE/DELETE and other-movie access, but the DB credential itself could update external_ids outside this adapter. **There is no RLS to make this a database-enforced single-row capability.** This residual permission requires explicit acceptance before provisioning. A narrower security-definer lock mechanism would require separate source/DDL design and qualification; none was added or assumed.

Credentials for the superuser were not exported. A future restricted secret can be supplied through a current-user/SYSTEM-only NTFS file mounted read-only; the adapter loads it inside the isolated process, not Docker arguments or Config.Env. No restricted secret exists yet. No account, grant, policy, pg_hba.conf or existing application credential was changed.

## Fresh production backup and real restore qualification

Existing backup permissions/infrastructure sufficed; no new production privilege or infrastructure change was needed. The existing ott_user was used **only for an explicitly authorized read-only backup**, never for a pilot. pg_dump used the existing DB container's local socket with username and --no-password; no credential was passed in arguments or dumped environments.

An exported REPEATABLE READ/READ ONLY production snapshot aligned both pg_dump and bounded-memory table hashing, so scheduled writes could continue without invalidating comparisons. No normal job or production backend was cancelled. Backup snapshot: **12:18:13SGT**; completed restore/hash comparison: **12:19:51SGT**.

- Fresh custom archive: `C:\Users\anadh\Development\indian-ott-tracker\backups\garividi-readiness-20261020\ott-tracker-20261020T041812Z.dump`.
- Size: 159846706bytes.
- SHA256: `890e4ddc4165382f851a786925c9b381c316aceab331642948ae677372897fcd`; reverified after restoration.
- All **88 table row counts and SHA256 hashes matched** the exported production snapshot, including user/admin, Games/Chess, Instagram, OTT, ratings, artwork metadata, credits and relationships.
- Representative preserved counts:50,000 movies;1,703,586 credits;992,705 images;88,815 ratings;37,325 OTT availability;62,671 OTT evidence. These are backup-snapshot counts, not new imports.
- pg_restore --exit-on-error returned0 in a uniquely named internal-network QA PostgreSQL16 container. Owner/ACL restoration was intentionally disabled; this proves database schema/data restore, not full cluster role/ACL disaster recovery.
- QA had no ports, production volume, broker, media or external route. Only the restore database received DDL/data. All created restore containers, volumes and networks were removed and absence verified.
- Archive and private stderr files reside under Git-ignored backups/, ACL-limited to the current Windows user and SYSTEM. No raw user rows, tokens or credentials were written to public evidence or logs; hashes/counts only. No database globals/password dump was taken.

This is now a **real production backup restore test**, unlike the earlier synthetic qualification. The snapshot is not authorization to restore over live production later. Do not overwrite newer records automatically; any corrective committed transaction needs separate approval. Ordinary background writes after the snapshot remain legitimate and are not described as assessment changes.

## Qualified source and runtime verification

All original qualification source hashes remain unchanged. A runtime-only copy of adapter.py, atomic.py and manifest.json was made locally, verified byte-for-byte. No copy/install occurred in production.

- Adapter SHA256:4dba6992430c7cfed9ece0fb93cefc0654383050fd671d547fa4661f6accf971.
- Atomic SHA256:4b4c1115b100363572df6770247fbd927ce76ef748a5e4a8ca567a593781bcd4.
- Manifest SHA256:`28466fbbb290aac5e7d6ce2d4edd68457a2c64c0e58394c17a4cdee4a2bb270b`.

Prior qualification remains43 adapter tests twice,20 PostgreSQL tests,24 regressions and hardened standalone CLI on the unmodified image. Those suites were not rerun because qualified code was unchanged. A new offline network-none/non-root bind-mount probe verified read/write/fsync on the actual protected durable journal directory, removed only its own probe file and created no invocation claim. The journal remains empty. Actual restricted-secret readability cannot be tested until that credential exists.

The database endpoint is verified as postgres:5432/ott_tracker, postgres alias on indian_ott_network, current DB IP172.21.0.3. Production DB volume identity is indian-ott-tracker_ott_postgres_data. No network/volume/configuration was modified. The new one-shot process would not replace any existing container.

## Blocked draft, command review and planning window

Operation ID: **0ec27293-cf07-4abf-8cb9-b93adfdf3b53**.

BLOCKED review-policy SHA256: **`03dbbf115d19bcf609c07b1c63af97d738e520f20a06c38995f170666a209ffb`**.

Policy file: ops/garividi-final-readiness-20261020/policy.review.json. It is a distinct new review artifact; the original incomplete qualified draft was not modified. database_user is deliberately null because no verified restricted account exists. No independent approval or invocation claim was created. Do not approve this blocked hash for execution.

Conditional planning window only: **October20,2026,14:00–15:30SGT**. Admission14:00–14:05; proposed one-shot commit deadline14:15; read-only post-verification by14:25; hard end15:30. No job, hold window or operation was scheduled. The standing holds remain active, but the window must be reconsidered if provisioning/preflight cannot finish beforehand. Provisioning completion, fresh evidence (within30minutes at admission), final exact policy/hash and explicit human execution approval are prerequisites. Do not carry the current evidence/hash into that window.

The exact current command layout, bound image, network, non-root/capability/resource restrictions, local mount paths and blocked policy hash are in **LAUNCH-REVIEW.md**. Independent-approval hash/file and credential file are explicitly absent placeholders. Therefore a final executable command cannot yet truthfully be furnished; the file is a review-only template, not a runnable approved operation. It contains no secret. The final authorized command/policy must be rehashed after provisioning and evidence refresh. No qualified adapter source change is needed for that finalization.

## Outstanding blockers and requested authorization

1. **Provision a suitable restricted login**, under separate explicit production authorization and coordinated hold-owner permission for that DCL exception. Proposed name ott_garividi_0ec27293 is only a proposal, not an existing verified account.
2. Explicitly accept the qualified lock's residual external_ids UPDATE capability, or authorize a separate local narrower-privilege design. Never silently reuse ott_user, drop the lock or change qualified source.
3. After authorized provisioning, re-audit effective inherited/PUBLIC rights, test secret handling with the restricted account, refresh source/target/ownership/conflict checks and complete a new final policy. Current evidence will be stale for the proposed window.
4. Obtain separate approval for the exact completed policy/hash/window and reviewed command. No approval is transferred from earlier attempts or this preparation.

Production assessment changes: **0 identity inserts,0 audit inserts,0 updates,0 deletes,0 role/grant changes**. No discovery path/consumer/job was activated; no service/worker was redeployed/restarted and no hold was released. The proposed pilot has not run and no attempt claim exists.

## Evidence

ops/garividi-final-readiness-20261020 contains sanitized security/catalog/index/ACL/membership results, fresh identity/ownership, hold replies, Docker/Celery snapshots, protected-target comparison, backup/restore hashes, runtime copies, blocked review policy, source/evidence hashes, command/provisioning review and filesystem/cleanup checks. The initial ACL inspection query had a diagnostic type-cast error; it rolled back and was corrected/repeated with SELECT-only SQL. Failure evidence was retained. No qualified source was edited to resolve it.
