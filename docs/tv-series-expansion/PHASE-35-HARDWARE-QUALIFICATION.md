# Phase 35 — Second-PC hardware qualification and setup readiness

27 October 2026, Asia/Singapore. **PARTIAL: diagnostic tooling and readiness review complete; actual second-PC hardware qualification PENDING.** No second-PC access is assumed. No installation, transfer, Docker operation, bootstrap, migration, firewall modification or deployment occurred.

## Evidence and actual hardware

Reviewed the Phase 34 report and inspected its inactive Compose/resource/network/transfer/fixture/approval package. Preserved historical evidence and completed TV work. Owner-reported information remains **16 GB RAM and 1 TB total disk capacity**. These are not diagnostic measurements. No sanitized second-PC diagnostic output has been received.

CPU **UNKNOWN**; operating system/version **UNKNOWN**; system architecture **UNKNOWN**; virtualization/hypervisor **UNKNOWN**; available disk **UNKNOWN**; disk type/health **UNKNOWN**; Docker/WSL installation **UNKNOWN**; adapters/routes **UNKNOWN**. Total capacity does not establish free space or SSD performance. No current workstation measurements, mocked values or old production Docker observations are substituted for second-PC evidence.

## Read-only diagnostic scripts

Prepared, but did not execute against any real machine:

- Windows: `ops/tv-series-phase35/diagnose-second-pc.ps1`.
- Linux alternative, only if Python 3 is already present: `ops/tv-series-phase35/diagnose_second_pc_linux.py`.
- Instructions and interpretation: `ops/tv-series-phase35/README.md`.

Both require explicit second-PC confirmation plus expected QA and production hostnames. The running host must match the supplied QA name and differ from the production name before collection. Windows additionally refuses when the known production/controller repository path is present. These are accident-prevention controls requiring accurate operator inputs, not cryptographic identity attestation. No hostname/serial/MAC/IP/SSID, password, token, user profile or unrelated personal file is intentionally included in output.

Windows collects allowlisted CPU model/core/thread/address-width and firmware/SLAT/VM-monitor fields; OS/build/architecture and RAM/free RAM; hypervisor presence/optional-feature state; selected drive capacity/free space; disk-media/health and physical mapping; adapter descriptions/state and default-route counts/indexes. Docker client metadata is queried only at the known installation path using `--version`; Desktop binary version is read locally. WSL uses only `--version` and `--status`, returning numeric versions/query status without distribution names. There is no daemon/context/ps query, WSL distribution launch, service start command, installation or automatic elevation. Missing rights/components become UNKNOWN. A user-specific/nonstandard Docker installation may need manual clarification; an absent known path is not universal absence.

The Linux alternative selects CPU/OS/memory/storage and adapter metadata from standard pseudo-files/local tools, strips network addresses and uses Docker `--version` only. It does not query the daemon or install missing tools. Physical ROTA/KVM indicators are hints; disk mapping, firmware and virtualization remain qualified by review. Native Linux Engine does not require a VM; Desktop/WSL/VM choices have different prerequisites. An active hypervisor can mask firmware flags, so a false/unknown field must be correlated rather than automatically classified FAIL. [Microsoft WSL command reference](https://learn.microsoft.com/en-us/windows/wsl/basic-commands).

Collectors emit sanitized JSON to stdout; neither writes a hardware report file automatically. The scripts are not setup scripts and do not qualify the target on their own. Instructions include the exact later invocation syntax, but **no diagnostic script transfer or target execution occurred**.

Verification performed locally was syntax parsing and synthetic testing only: PowerShell AST parser **0 syntax errors**, 14 command names inspected; Python syntax **2 files PASS**; **6 mocked diagnostic tests PASS, 0 failures/errors**. Tests cover target refusal before collection, missing/ambiguous confirmation, environment isolation/no shell, unavailable tools/error redaction, selected hardware/network fields and continued PENDING status. No real subprocess was allowed by the outer test guard. An initial synthetic test used a POSIX-path comparison on Windows; correcting the fixture to compare normalized paths resolved it. This was not a hardware diagnostic failure. Windows collector runtime/CIM behavior remains unqualified until run on the actual target.

## Suitability and 16 GB allocation

The reported RAM matches the preferred planning tier. Conditional requirements remain x86-64 for the current linux/amd64 template, practical four-core capacity preferred, supported OS/backend, healthy writable QA storage with **60 GiB free minimum, 100 GiB preferred**, and enough currently free RAM. A 1 TB total drive could satisfy this, but no assumption is made about occupancy, health or type.

If those conditions pass, the proposed caps support small functional QA: PostgreSQL **1,024 MiB/1 CPU**, Redis **128 MiB/0.25 CPU**, FastAPI one worker **512 MiB/1 CPU**, prebuilt React frontend **128 MiB/0.5 CPU**. Total service caps are **1,792 MiB/1.75 GiB, 2.75 CPUs, 256 PIDs**, with equal memory/swap caps; tmpfs is charged within actual backend/cgroup accounting rather than assumed free extra memory. PostgreSQL proposed shared buffers 128 MiB, max connections 20; API pool 5/overflow 0; Redis maxmemory 32 MiB.

For Windows, consider a **4 GiB Docker/WSL backend budget** only after actual diagnostics and backend review. Retain roughly 6 GiB for OS/background applications, 0.7–1.5 GiB for one browser and at least 2 GiB unallocated host headroom; these are planning estimates, not new settings. The nominal 16 GB figure must be reconciled with actual usable memory and existing workloads. Run builds separately with QA stopped to avoid the additional estimated 1–2.5 GiB build peak. On native Linux use the same conservative host/browser/headroom reserve without a Desktop VM cap. Stop on OOM, sustained swapping or insufficient headroom; do not automatically enlarge limits.

A qualifying machine should run PostgreSQL, Redis, FastAPI, static React and one serial browser for synthetic functional testing. No throughput, parallel E2E, load-test or accessibility qualification is inferred. Disk/CPU constraints may make installation/build/database tests slow. Docker Desktop's documented Windows minimum includes 8 GB RAM and virtualization/support prerequisites; meeting memory minimum alone is insufficient. [Docker Windows requirements](https://docs.docker.com/desktop/setup/install/windows-install/).

**SECOND-PC HARDWARE remains PENDING** because none of the critical actual diagnostics is available. No purchase, OS reinstall or BIOS change is recommended before that evidence.

## Network review and separate approval request

The proposed topology remains a separate local QA daemon on the second PC, internal bridge and QA-only volumes; only the QA frontend may later bind 127.0.0.1:18080. API/PostgreSQL/Redis have no host ports. The existing shared production daemon must never be selected. A separate PC or internal Docker bridge alone does not prevent home-LAN production access or another local Docker writer.

`ops/tv-series-phase35/network-approval.NOT-APPROVED.md` prepares a separate G2 request: offline physical/interface posture, host/VM IPv4+IPv6 non-loopback/forwarding denial outside the QA bridge, no proxies/DNS/QUIC/gateway bypass, no public listener or remote daemon, and controller-only daemon write access. This covers production PostgreSQL/Redis, Docker and administration/API endpoints broadly; port examples are not a substitute for denying other routes. It does not resolve or probe production addresses. A firewall cannot distinguish a TLS administration path safely by ordinary port rules, so the boundary denies production network access rather than allowing public HTTPS with path assumptions.

No executable firewall patch is prepared while the OS/backend/interface mapping is unknown. The later exact patch must account for Docker forwarding and WSL/VM paths; Docker documents that published traffic may bypass ufw's expected path. Rule-set ownership, local-console recovery and rollback of only approved second-PC changes must be reviewed before approval. [Docker packet-filter/firewall behavior](https://docs.docker.com/engine/network/packet-filtering-firewalls/).

No firewall or daemon configuration was modified. No production service was probed. Global writer exclusivity and independent security approval remain unresolved; the existing launcher deny gate is unchanged. **NETWORK ISOLATION: DESIGN ONLY.**

## Image and bootstrap readiness

All four Phase 34 image markers remain unresolved; no image is declared available for the second PC. The older Phase 28 cached images do not satisfy new API/frontend/DB/cache wrapper images. No image download, build, export/import, registry login or target Docker inspection occurred. **QA IMAGES: PENDING.**

Prepared `ops/tv-series-phase35/bootstrap-and-images.PROPOSED.md` to specify the remaining work safely:

- Record each artifact's exact source/version/license, parent and final immutable repository digest, target-local image ID/platform, clean dependency-lock/build inputs, archive SHA-256 and provenance/trust limitations. Offline acquisition/import needs its own artifact scope; no production application-image/cache export.
- Implement/review all referenced start and health wrappers, QA-only connector/bootstrap and standalone frontend build. QA environment variable names do not by themselves prevent current app settings imports. The 42 historical candidates remain unapproved and do not close shared-model/settings/router dependencies.
- Resolve **fresh NoCopy volume ownership**: non-root, cap-drop-ALL services cannot assume permission to initialize a root-owned empty local volume. Determine pinned-image numeric IDs and approve an exact safe solution. Do not chown production/host folders, use chmod 777, add root privileges or silently create a fifth helper container. Any selected one-shot permission initializer needs separately enumerated scope and approval.
- Keep G5 workload starts distinct from G6 database bootstrap/schema/fixture approval. PostgreSQL first start can initialize catalogs; coordinate both approvals or use a reviewed waiting gate. No startup Alembic or production migration chain. Map invented fixtures with source assertions/subject/provider/FK closure and least-privilege qa_app; no production users/data.
- Healthchecks must be bounded and side-effect free: DB liveness/schema readiness are distinct, Redis authenticates and PINGs, API is unready without schema, frontend health is not UI/API qualification. Validate writable QA-only socket/tmp directories with read-only roots and actual users. Failed health must not trigger automatic security relaxation.
- Preserve service caps/log rotation, monitored local-volume growth and disk reserve. Default local volumes have no hard per-volume quota; stop rather than prune unrelated resources.

These are explicit contracts and stop conditions, not executed bootstrap code. Runtime wrapper behavior, permissions, image provenance, schema compatibility and offline artifact completeness remain PENDING. The Phase 34 package stays inactive/PARTIAL.

## Exact approvals and first next step

All seven setup approvals remain **NOT APPROVED**:

1. **G1 software installation:** physically identified second PC, selected supported OS/backend, versions/licenses/package hashes and precise firmware/WSL changes if required; no implicit reinstall.
2. **G2 network/firewall/daemon:** actual second-PC interfaces, exact host/VM policy patch, offline posture, daemon ACL/controller design and recovery. No production-machine/router change.
3. **G3 QA transfer:** stable capture, exact owner-approved file/artifact allowlist/hashes/destinations; no .env/secrets/backups/media/Pinterest/held worker/auth/recovery files.
4. **G4 create-only:** exact reviewed image IDs/digests, target daemon/fencing, four stopped containers, dedicated network/two volumes and resource caps. Any permission helper is additional explicit scope.
5. **G5 service startup:** enumerated services/order/duration/supervision, no automatic starts/restarts.
6. **G6 synthetic initialization:** exact catalog/role/schema/fixture operations and ownership solution, QA-only database/volume identity; no production migrations.
7. **G7 runtime isolation:** exact synthetic controls and route/credential/mount/quota/browser/lifecycle checks, separately approved; no production payloads or probes.

**First separately approvable step is D0, diagnostic-only evidence collection—not software installation.** Request approval to transfer only the applicable read-only collector plus instructions/hash to the physically confirmed second PC, execute it locally without installing/elevating/changing anything, and return only its sanitized JSON. D0 does not approve QA source/image transfer or any G1–G7 action. These script transfers/runs have not occurred. Once actual results arrive, evaluate them and submit the precise G1 installation/backend proposal; G2 requires an actual platform-specific control patch and independent review.

## Preservation and final status

Added only this report and `ops/tv-series-phase35/` diagnostic/instruction/test/evidence files. Existing application, TV development, Pinterest, Celery, authentication, recovery, production configuration and all Phase 34/prior evidence were preserved. Closing hashes verify 860 baseline paths with no differences. No production credentials were accessed; no Docker resources created/modified or production container restarted by this phase. This is task-action/source evidence, not a live production integrity audit.

PHASE 35 PARTIAL; SECOND-PC HARDWARE PENDING; CPU UNKNOWN; OS UNKNOWN; VIRTUALIZATION UNKNOWN; AVAILABLE DISK UNKNOWN; QA IMAGES PENDING; NETWORK ISOLATION DESIGN ONLY; PROTECTED ARTIFACTS UNCHANGED; QA RESOURCES CREATED NONE; PRODUCTION UNCHANGED; DEPLOYMENT NO-GO. Independent security approval and the prior screen-reader/shared-workstream/release holds remain pending or held.
