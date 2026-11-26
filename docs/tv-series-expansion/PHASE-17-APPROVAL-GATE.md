# Phase17 — independent QA approval gate

25 October 2026, Asia/Singapore. **BLOCKED. SYNTHETIC QA PROVISIONING: NO-GO. PRODUCTION DEPLOYMENT: NO-GO.**

## Evidence and form updates

Used the existing Phase16 custodian and quotation JSON files. Added only source-supported role responsibilities/access boundaries, explicit unresolved acceptance-date/account-ownership/retention fields, and dated official pricing reviews. All names, acceptances, owner authorization, account IDs, lease dates and quoted totals remain blank/false/null. No approval inferred from this prompt or repository ownership. No new architecture, runtime implementation or Phase16 synthetic tests.

Infrastructure custodian: **MISSING**. Authority custodian: **MISSING**. Audit custodian: **MISSING**. Each needs name, account/role ownership, defined scope/access boundaries, independent device/recovery custody, explicit acceptance, dated acceptance evidence and emergency/recovery contact. One person controlling all accounts/devices/recovery references does not establish administrative independence; all trusted history could roll back together. Independent qualification remains blocked, even if three role names are supplied.

Retained technical manifest SHA256 `08f4d6e844fa61a5bdc694894293f841021a5f42d1220e4e307d288f5d20ee9f`. The two authorized form amendments now have SHA256 `db8147492497fdb2668c32b19488e02f413f7622c9e5d75cf13820e756c26da8` (custody) and `62ce0b07b765b4b4b8d725a10ecfb7afcf6ba4a015af0a965340d31fd986c8db` (quote). The original manifest was deliberately not regenerated: **59 other technical entries unchanged**, all **857 prior protected paths unchanged**. No frozen image, authentication runtime, startup guard or migration modified. Final approval must separately bind the filled forms and final resource parameters, not pretend the amended forms still match the historical manifest.

## Pricing verification — not a quotation

**Verified seven-day total: UNVERIFIED. SGD235 ceiling: UNVERIFIED.** The old SGD189.38 arithmetic reproduces, but its provisional allowances, FX and tax assumptions are not verified quotations. Every quoted SGD line and verified_total_sgd remains null. Public price review dates/sources are recorded against all12existing cost lines; none was promoted into quote_date/quote_evidence or approved_by.

Published calculations reviewed2026-10-25: [DO Regular4vCPU/8GiB](https://www.digitalocean.com/pricing/droplets) USD0.07143/hour *168hours = **USD12.00024 before FX/tax**, versus USD48monthly cap. Regional SKU availability/account quote remains unconfirmed. [Billing terms](https://docs.digitalocean.com/products/droplets/details/pricing/) include60second/USD0.01minimum and continued charges when powered off. [Volumes](https://docs.digitalocean.com/products/volumes/details/pricing/) USD0.10/GiB-month implies USD4full-month equivalent for40GiB; this is not an exact seven-day or retention-tail invoice.

[AWS KMS](https://aws.amazon.com/kms/pricing/) key storage is USD1/key-month prorated hourly; asymmetric Sign/Verify request usage is outside its request free tier. Exact Singapore RSA request charges/volumes remain unquoted. The [IAM RolesAnywhere announcement](https://aws.amazon.com/about-aws/whats-new/2023/12/iam-roles-anywhere-additional-aws-regions/) states no additional service fee, but does not establish zero CA/issuer/HSM/broker cost. General examples were not substituted for regional quotations.

Remaining official service sources, each reviewed2026-10-25 and recorded in worksheet: [Lambda](https://aws.amazon.com/lambda/pricing/), [API Gateway](https://aws.amazon.com/api-gateway/pricing/), [DynamoDB](https://aws.amazon.com/dynamodb/pricing/), [S3](https://aws.amazon.com/s3/pricing/), [CloudTrail](https://aws.amazon.com/cloudtrail/pricing/), [CloudWatch](https://aws.amazon.com/cloudwatch/pricing/), [ECR](https://aws.amazon.com/ecr/pricing/). Need regional rates, exact usage/history fanout, GB-seconds, storage/versions/WAL, traffic routes and registry retention. Pricing-page reviews do not constitute verified service quotations. No assumed credits/free tier. Any mandatory paid admission, custodian, broker or cleanup services must also be included in the total or resolved by an explicit owner budget/scope decision; they are not assumed free. [IRAS guidance](https://www.iras.gov.sg/taxes/goods-services-tax-%28gst%29/consumers/purchasing-remote-services-from-overseas-service-providers) informs the9%planning assumption only; vendor/account applicability and dated FX/fees remain unresolved.

Use tax/FX-inclusive SGD costs for the **entire obligation**, then add10%contingency once: `round(sum(gross SGD service obligations) * 1.10, 2)`. With null lines there is no total, not zero cost. If the evidenced total exceeds235, STOP and obtain an owner budget/scope decision; do not weaken mandatory controls.

Retention is per object/entry, not only the compute week:14dayminimum locked receipts/synthetic backups,30dayaudit/log retention. A last-day7receipt/backup can retain through day21; last-day7log through day37. Histories/keys/evidence remain until continuity verified and approved disposal. Quote volumes, registry, S3 versions/requests, logs, key lifetime and any cleanup/transfer charges through that tail, plus selected storage-class minima. Power-off is not compute disposal. Remove only approved synthetic IDs; never delete trusted references to hide conflict or lower the bill.

## Validation results

**TECHNICALLY VALID: YES** for unresolved draft forms. Duplicate-key/nonfinite rejection, JSON syntax, required fields, scalar/list/dict types, three roles/twelve distinct services, date types where populated, shared235ceiling,10%contingency and populated local references/hash bindings checked. Published compute/volume arithmetic and the old provisional model arithmetic reproduce.

**EVIDENCE COMPLETE: NO. OWNER APPROVED: NO.** All role evidence/dates remain missing; twelve quoted totals/dates/references, actual tax/FX, final manifest parameters, lease/retention acceptance and signed owner record remain unresolved.

Existing validator `.venv/Scripts/python.exe ops/tv-series-phase16/approval_gate.py` ran and returned **exit78/BLOCKED with27blockers**. Its arithmetic result is UNVERIFIED. It is a coarse gate: it does not independently authenticate evidence or fully enforce acceptance dates, retention acceptance, final resource-manifest hashes and every schema type. Therefore its potential future success alone is insufficient; the supplemental checks/human evidence review above remain mandatory. No validator/runtime code changed and no synthetic tests repeated.

## Exact owner decision request

Approve only after completing existing files and supplying:

1. Three accepting independent custodians with the role-specific information listed above; confirm separate authority/audit account/device/recovery custody and trusted-new-host-root boundary.
2. Final resource manifest/parameters: DOsgp1 Ubuntu24.04,4vCPU/8GiB,40GiBempty encrypted volume, <=168hlease; separate AWSap-southeast-1 authority/audit accounts, IAM gateway/Lambda/DynamoDB, signed locked receipts/audit, private TLS/SigV4 bridge, reviewed external image admission, monitoring, synthetic off-host backups and ID-allowlisted cleanup. Exact account/role/key/bucket/epoch/network/registry/code-version parameters still missing. Current resource-parameters.json SHA256 `cbaa1190b72b89c3c5291cb08260e5baddb747da628c327809a1b3c95838059e` is **draft, not final**. External admission remains an unfinished integration requiring independent review; no phantom priced/operational resource assumed.
3. Dated regional quotation or explicitly reviewed provider-price calculation with actual quantities/assumptions, final grossSGDtotal+contingency <=235, no missing service/retention/cleanup obligations, vendor tax treatment and FX evidence.
4. Explicit UTC start/end <=168hours, retention/tail costs and disposal acceptance, plus manifest/form/quote hashes bound to an auditable owner authorization. This prompt is not that authorization.

Unsigned approval statement template (placeholders intentionally unresolved):

> I authorize **only OTTTRACKER-SYNTHETIC-QA provisioning** against final resource manifest [path+SHA256], retained technical baseline `08f4d6e844fa61a5bdc694894293f841021a5f42d1220e4e307d288f5d20ee9f`, filled custodian form [SHA256] with [three names/roles and dated acceptance references], and verified quotation [reference+SHA256] for SGD[total, <=235] including taxes, usage, contingency and retention/cleanup tail. Lease [startUTC] through [endUTC], maximum168hours. I accept14dayreceipt/backup and30dayaudit retention per object/entry, independently approved key/history disposal and the named trusted-host-root boundary. Excluded: production deployment/database access/credentials/migrations, protected backups/media, TV activation, quarantined runtime changes and security-hold removal. Signed [owner/date/evidence reference].

**STOP/GO:** accepted adequate independent custody AND final matching manifest AND verified total<=approved235 AND explicit seven-daylease AND accepted retention/cleanup AND auditable owner authorization are all mandatory. Currently missing: **PROVISIONING NO-GO**. Even if every file later validates, stop until separate explicit provisioning authorization is recorded. No production approval requested.

## Production protection and changed scope

Changed only the two existing approval JSON files; created only this report. No new implementation/testing phase, code changes, paid resources, cloud-account access, production/database/container/Cloudflare/backup/media access or modifications. **Production unchanged by this task**, not a fresh live health/drift attestation. All release/security holds remain. Phase16 technical candidates and61/61synthetic evidence preserved.
