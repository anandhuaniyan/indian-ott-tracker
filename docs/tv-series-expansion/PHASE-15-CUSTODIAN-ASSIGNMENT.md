# Independent custodian assignment — owner form

CUSTODIANS REQUIRED; none designated or accepted by this work. Fill `ops/tv-series-phase15/owner-approval.json` with non-secret evidence references only. Never put keys/tokens in this file.

Infrastructure custodian: named operator/backup operator; dedicated device and credentials; DO account/SSH/firewall/OS patching/LUKS and host recovery; signed-manifest executor and immutable policy root. No audit object deletion or authority policy write. Host root remains trusted and can bypass same-host admission; document that accepted boundary explicitly, or reject design and use stronger external execution controls. The old Windows host must not retain new cloud/root/signing/rollback/DNS control credentials.

Authority custodian: separate independently controlled AWS account, MFA/short-lived roles; controls authority identity/epoch, KMS/runtime deployment, conditional state, availability, approved recovery procedures. Runtime role has no IAM/CloudFormation/table restore/delete privilege; read and transition callers receive narrow execute-api paths. No audit retention override. Cannot self-approve recovery release.

Audit custodian: separate AWS account and credential owner, Object Lock compliance retention, version-aware integrity verification, KMS custody, evidence access and hold/recovery attestation. App/authority roles can append exact-epoch receipts, not delete or shorten retention. Verifier read role independent of writer. Source-account CloudTrail delivers to this account; verify delivery, do not infer it from bucket existence.

Owner fields for every role: legal/display name, acceptance date/evidence, organizational/account separation evidence, device/key custody, scoped roles, recovery contact, emergency backup operator, incident communication, retention approval, conflict disclosure. Distinct account numbers alone do not establish independent administration. Shared root/device/recovery mailbox can defeat separation. Avoid one person controlling authority and audit or independently approve and record residual risk; do not call it independent without evidence.

Emergency: quarantine authentication, retain all evidence and last trusted serial; authority and audit custodians reconcile continuity. Two-person documented release only after trusted history restored, not key deletion or baseline reset. Rotate compromised credentials under separate authorization. This task does not designate people, book a maintenance window, send requests or remove holds.
