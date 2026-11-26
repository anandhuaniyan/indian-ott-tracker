# Restricted PostgreSQL source-scope qualification — October20,2026

**GO for separate production application approval, subject to fresh application preflight. No production security change was performed.**

## Exact proposed difference

Prepend this prefix before every existing general record, leaving existing authentication records byte-for-byte intact:

```conf
# Prepend before every existing broader authentication rule.
local all ott_garividi_0ec27293 reject
local replication ott_garividi_0ec27293 reject
host replication ott_garividi_0ec27293 all reject
host ott_tracker ott_garividi_0ec27293 172.21.0.0/16 scram-sha-256
host all ott_garividi_0ec27293 all reject
```

Local proposed-prefix.conf SHA256: **6070036bebb02e5a20e93f9b87920d10a4d074c2f2f1867d0703d350dfa7f1a0**. Harness qualify.py SHA256: **0ae1e3718d347a5fd80711ed4739376c261ecbb5416280d3cbe4ef11d60cac64**. These are local artifact hashes, not a claim about an applied production file. No source substitution to another CIDR occurred.

This replaces the previous proposal's local target allow and all-address TCP target allow with socket rejection and the explicitly approved IPv4 CIDR. Exact role matching preserves all other roles' authentication behavior. Physical replication is rejected explicitly because HBA database all does not match physical replication. Logical replication uses a database connection: other databases are rejected; use of replication protocol within ott_tracker must additionally be denied by the required NOREPLICATION/non-superuser role privileges. No HBA-only claim of row or SQL-command isolation is made.

## Effective rule order

1. Pilot local-database rejection.
2. Pilot local physical-replication rejection.
3. Pilot TCP physical-replication rejection, any address.
4. Pilot ott_tracker TCP allow, only172.21.0.0/16, SCRAM password required.
5. Pilot any-other TCP rejection, including IPv6 and loopback outside the approved CIDR.
6. Existing production-equivalent rules unchanged: local all/all trust; IPv4/IPv6 loopback all/all trust; local/loopback replication trust; host all/all/all scram-sha-256.

Current production's previously inspected seven rules have no includes. QA additionally tested a first include containing the prefix followed by an include containing the existing rules. pg_hba_file_rules confirms flattened order and filenames in effective-rule-order.json. Reversing the includes demonstrably allowed a forbidden loopback connection through the earlier trust rule; this is a negative control, not an acceptable application configuration. The correct prefix was restored afterward. Existing future include directives must never precede the protective prefix.

HBA include filenames use unquoted or double-quoted syntax. The isolated harness initially used SQL-style single quotes, which HBA treated as literal filename characters; correcting quoting restored parse success. [PostgreSQL16 authentication documentation](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html) describes include insertion and first-match behavior. [pg_hba_file_rules](https://www.postgresql.org/docs/16/view-pg-hba-file-rules.html) reports the file contents and parse errors, not by itself proof of the active configuration.

## Isolation and source-network evidence

Read-only Docker inspection confirms indian_ott_network still uses172.21.0.0/16 with gateway172.21.0.1. No production container was joined to another network, restarted or changed.

Docker cannot create an overlapping second bridge for the production CIDR. To test the exact CIDR without touching that network, the first QA PostgreSQL16 server used network mode none. A short-lived setup helper added172.21.254.10 and172.22.254.10 as addresses inside only that private network namespace. The helper required root and NET_ADMIN there; it had no production network attachment. PostgreSQL reported the actual test client address, proving success at172.21.254.10 rather than merely mocking a CIDR matcher. The outside172.22.254.10 path was rejected. IPv4/IPv6 loopback paths were rejected too.

A separate internal Docker bridge and second QA server with the identical HBA prefix tested an actual client on another Docker network. The chosen subnet did not overlap172.21.0.0/16. That client received an explicit HBA rejection even with the correct QA credential. Network details are in network-evidence.json. Both QA servers and the internal bridge were removed and absence verified.

This validates PostgreSQL matching against observed source addresses. It does not prove every Windows/Docker NAT, host-forwarding or externally routed path preserves the original source address. A forwarded connection translated to an allowed172.21 address is allowed by this rule if it also authenticates. That is a residual network-boundary limitation, not evidence of a universal Docker isolation boundary.

## Complete isolated results

Final unchanged suite ran twice: **74/74 checks passed in each run; zero failed checks**. Evidence qualification-run1.json and qualification-run2.json. The same source hash applied to both passing runs.

- Exact production PostgreSQL16 image: sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20.
- Correct-password target connection accepted from the exact approved test source; reported client address captured.
- Outside-CIDR IPv4, loopbackIPv4/IPv6 and local target socket rejected.
- postgres and template1 rejected via approved, outside and socket paths; a newly restored database rejected from the approved source.
- Physical replication explicitly HBA-rejected on approved, outside and loopbackTCP paths. Logical-replication startup to the target is separately tested and denied by the required NOREPLICATION role privileges.
- Wrong and missing passwords denied from the approved source; no fallback to broader rules.
- Existing administrative account connects to all three databases over socket, loopbackIPv4/IPv6, approved and outside addresses.
- Unrelated business-table read denied; PUBLIC CONNECT remains true but cannot bypass HBA.
- Correct and reversed include order tested as positive and negative controls.
- Exact approved worker image driver connects to the isolated target as UID65534 with read-only filesystem, all capabilities dropped and no-new-privileges. Only SELECT/read-only transaction used, no adapter operation, authorization, claim or pilot INSERT. Client address172.21.254.10/32 was correctly interpreted as172.21.254.10.
- TCP pg_dump/pg_restore succeeds over the outside source for ott_user; synthetic protected-table hashes match. Monitoring query, pg_isready, VACUUM and rollback-only migration DDL succeed in QA.
- Invalid HBA produces catalog parse errors. pg_reload_conf returning true only acknowledges the reload signal; server logs confirm the malformed file was not reloaded. The previously loaded working restrictions remain active. This demonstrates why signal success must not be considered successful configuration application.
- Restoring the original QA HBA and reloading restores baseline authentication; synthetic protected-record hash stays unchanged. Reapplying the valid prefix restores restrictions.
- Separate actual Docker bridge client rejected; cleanup checks pass for both QA servers and network.

No real production records or credentials were copied into QA. QA-only passwords were supplied through stdin/private files, never command arguments or retained diagnostic evidence. No production role was created or provisioned. The synthetic fixture is not a replacement for the prior real production backup/restore or full adapter transaction qualification.

## Harness corrections during development

Earlier development runs stopped for QA-harness issues: the setup helper inherited the image's non-root user; network mode none has an explicit Docker network entry; include files required readable service ownership and proper HBA filename quoting; the driver returns inet text with /32; and Docker does not permit attaching a network-none container to a second bridge. These were corrected without changing the target CIDR, weakening assertions or touching production. The alternate bridge test now uses its own second disposable server. Both final complete runs passed unchanged. Earlier development failures are not presented as passing qualifications or production failures.

## Scope impact and one-shot path

Only ott_garividi_0ec27293 is matched by the new prefix. Existing application/admin/backup/monitoring/maintenance accounts retain the same broader rules, privileges and credentials. No SQL GRANT/REVOKE, PUBLIC ACL change, migration or application-record change is required for the authentication prefix. A future one-shot container on indian_ott_network should present a172.21 client address; the same image's driver and hardened non-root mode were validated in QA. Actual production authentication with that future account remains untested because creating/provisioning it is explicitly outside this authorization. Before pilot execution, verify its real observed source address and target/denial behavior after separate provisioning approval.

The old qualified adapter, manifest, atomic implementation and prior qualification sources remain unchanged. No completed adapter operation or live execution approval was created. Both discovery paths and production holds were not changed or released. This local-only qualification does not assert a new full production health/hold-owner acknowledgment checkpoint.

## Full-subnet security assessment and narrower alternatives

The approved /16 admits any client that reaches PostgreSQL with an observed172.21 source and the pilot credential. It does not identify one container. Host/gateway traffic, another attached container or a multi-network client using its approved-subnet interface may be accepted with that credential. The tested outside-only network is denied. PostgreSQL role privileges, a strong unique short-lived secret and frozen-adapter safeguards remain mandatory. Existing external_ids UPDATE and movies.id UPDATE privileges are not reduced by HBA; outside the adapter they remain write capabilities. PUBLIC TEMPORARY and catalog/routine access also remain. Existing trusted local administrator paths remain trusted for other accounts. SCRAM authenticates the role; production's previously observed ssl=off means this does not add SQL/result encryption.

A future /32 allow for a statically allocated one-shot container is practical without replacing existing services: confirm a free in-subnet address, have Docker IPAM allocate it to the separately authorized one-shot container, bind policy and HBA to it, verify actual observed source, and stop on address drift/conflict. An address is not a cryptographic identity and must not be assumed available before allocation. This alternative needs separate scope approval and qualification; it was NOT substituted for172.21.0.0/16.

A dedicated new Docker network would require attaching the running PostgreSQL service or a separately secured proxy to that network, adding production network/infrastructure changes. It does not meet this operation's no-change-to-running-services scope by itself. A proxy must also prevent direct bypass. Mutual TLS would provide a different identity boundary but requires separately approved server/client configuration and qualification.

## Configuration-only rollback plan for future approval

Before production application, reconfirm holds and the owners' specific security-change exception; capture fresh fingerprints, HBA/include tree, exact bytes/hash, ownership/mode and loaded-rule evidence; retain an existing administrative session. Preserve a protected original file. Apply only the reviewed prefix before all general rules. Preserve ownership/mode, inspect file errors/order, then reload only with explicit production authorization. Poll server logs and authenticated checks; neither pg_reload_conf success nor the file view alone proves active behavior. No container restart is needed for the reload.

On failure, stop the pilot/provisioning path. If no concurrent change occurred, restore the exact saved original configuration with its metadata, perform the explicitly authorized reload, verify errors/order and administrative connectivity. If a concurrent change exists, stop rather than overwrite it. HBA rollback removes this login restriction and does not terminate existing connections; any later credential disable or session termination needs its own authorized scope. Provisioning should therefore follow successful isolation verification, not precede it. Never automatically proceed to the Garividi transaction after configuration success.

## Recommendation

**GO for separate approval of this exact CIDR-restricted prefix and controlled configuration-only rollback, conditional on fresh production preflight and both owners' explicit permission.** This document is qualification, not production application authorization. No production configuration reload, account provisioning, pilot execution, task dispatch or hold release is authorized or performed here.
