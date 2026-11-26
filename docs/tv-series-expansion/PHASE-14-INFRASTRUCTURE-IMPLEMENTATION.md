# Phase 14 — infrastructure implementation

25 October 2026, Asia/Singapore. **Local review artifacts prepared; independent host NOT PROVISIONED. Infrastructure deployment remains BLOCKED.** No spending, cloud access/provisioning or production action occurred.

## Exact scope and preservation

New files only in `ops/tv-series-phase14/` and the eight PHASE-14 reports. Reconciliation verifies739 protected identities:681 existing source files,34 Phase 12 artifacts,20 Phase 13 artifacts and four frozen archives. Git HEAD stays `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`; dirty worktree was not staged/reset/cleaned. All named Phase 13 reports and Phase 12 manifest were reviewed. Existing authentication/security, migration, TV, Journey, Chess/Games, Instagram and OTT correction holds remain. No other workstream file or frozen candidate was overwritten.

Approved runtime `app/core/recovery_admission.py` remains SHA256 `5fe457a6657852ed549f6499333b099c4842d8c67f60aa0895bd69f70df8f780`; startup guard remains `401f30df72d307908ead97cfa9bcc28664d286ce812b321a5047f14eedc5af43`. Historical revisions and c13→c14→c15→s01 ordering are unchanged. No extra auth runtime adapter was installed.

## Host implementation

`host/cloud-init.yaml` stages Ubuntu 24.04LTS, minimal packaged Docker/Compose, SSH, UFW, audit, unattended security updates and cryptsetup. HTTPS APT mirrors avoid a dependency on public port80. SSH is key-only, root/password/interactive login and forwarding disabled, restricted to the custodian. `appoperator` has no login shell, sudo or Docker group. The custodian's root access is an explicit trusted role; a compromised Linux root can bypass local controls.

`host/render_host.py` is a pure request renderer: requires designated custody/secure device, a single fixed admin IP, a valid Ed25519 public-key encoding and matching registered fingerprint, reviewed OS/region and explicit VPC/volume identities. It does not call DigitalOcean or read tokens. Shipped owner-missing example exits 78. `firewall.example.json` permits inbound SSH only from the supplied custodian address; outbound DNS/NTP need specific approved destinations and HTTPS is allowed. No public5432/6379/8000or unsolicited443ingress is proposed. Cloud-init UFW is supplementary; Docker can bypass local filtering, so cloud firewall/no published ports are necessary. Private stack networking is internal.

Encrypted storage is an attached20 GiB budget example with LUKS2inside provider storage; real required size/recovery policy remains unqualified. `initialize_storage.sh` never runs automatically. It requires a separate explicit new-empty-QA-volume authorization, checks device/mount/signatures and typed resolved path, then prompts for a passphrase on the custodian terminal. It is destructive to that approved empty disk; no production media device is allowed. No unlock key is in userdata/repository. Docker's data-root is under `/srv/ott-qa`, and systemd refuses Docker without that mount. Custodian manual unlock/recovery-key custody and actual reboot testing remain required.

`compose.qa.yaml` is a staged, profile-only PG16/Redis definition, with no public ports, no API, no automatic DDL and no trust seed. Registry digests, encrypted-root path and `/run` secret files must be supplied. PG TLS/SCRAM/HBA/identity-map config is mounted read-only; initial migration role is not an application identity. Redis ACL is an external secret, not an anonymous public cache. CPU/RAM bounds, Redis cap-drop/read-only settings and service labels are included. Docker/PG image boot, certificate ownership, cloud-init/systemd execution and LUKS recovery on actual Ubuntu have **NOT BEEN TESTED**; YAML parsing is not host qualification.

Logging is staged via journald/auditd plus a TLS collector template requiring a separately approved CA/collector and rsyslog packages. Never forward capabilities/cookies/request bodies/SQL parameters. The health timer deliberately fails until readiness prerequisites exist; its marker is not proof of app/DB/authority health. Remote component/retention/quarantine checks and alert delivery must be configured and tested independently. Security update automatic reboot is disabled; planned reboot/update custody is required to avoid the prior Desktop-style shared interruption. No existing updater settings were changed.

## Administrative separation and cloud definitions

Infrastructure custodian controls new Linux/root/host recovery and fixed executor. Application operator submits signed approved releases/config and monitors outcomes; no raw Compose, shell, socket or signer custody. Security authority administrator owns epoch/history/admission approvals and separate audit custody. Same administrator or control device across every account defeats the claimed boundary. **Independent custody BLOCKED: no people/accounts/devices designated.**

AWS JSON CloudFormation definitions prepare encrypted/PITR/deletion-protected DynamoDB, retained compliance-versioned receipts and a retained multi-region administrative/data-event trail referencing an approved central log bucket. Templates do not create an application-facing Lambda endpoint, bootstrap trust or assume control credentials. IAM/ARN placeholders and parameters must be resolved/reviewed before provider validation. No AWS SDK/CLI or CloudFormation service validation ran; boto3/cfn-lint and Terraform are not installed in the current local environment. Local structural checks are not provider-schema/IAM evaluation. [CloudFormation DynamoDB properties](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dynamodb-table.html).

## Backup/recovery and next step

Reproducible host config plus custodian-held LUKS recovery keys, approved off-host base/WAL/data backups and independently retained authority receipts form the proposed recovery plan. General RPO <=15 minutes/preferred 5and zero lost acknowledged security changes are still unqualified. A VM snapshot does not supply that guarantee. No protected archive was accessed. Exact future commands and approval guards are in `runbooks/provisioning.md` and `runbooks/restore-approved-target.sh`; they were not executed.

Owner must name separate custodians, select accounts/regions/secure devices, approve retention and a bounded synthetic QA provisioning/spending plan, resolve the budget overrun scenario and authorize only the reviewed resource change sets. Production migration/deployment, protected-data access and any quarantined runtime change remain separate approvals.
