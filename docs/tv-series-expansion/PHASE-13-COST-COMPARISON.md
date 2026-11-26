# Phase 13 — cost comparison

25 October 2026, Asia/Singapore. **Provisional planning estimate, not a vendor quotation or approved purchase.** Recommended strategy 2 low-volume incremental infrastructure budget: **SGD 125–235/month**, including 10% reserve. Labor, taxes, existing hosting and data migration are separate. No resource was purchased.

## Sources actually checked

- DigitalOcean Basic list:8 GiB/4 vCPU/160 GiB SSD USD 48/month;4 GiB/2 vCPU USD 24/month. These are public listed examples, not proof of capacity, regional stock or quoted production configuration. [Official Droplet prices](https://www.digitalocean.com/pricing/droplets).
- Basic daily VM backups are30%of VM cost: USD 14.40 on USD 48. Disk snapshots are not the required continuous PostgreSQL WAL recovery. [Official backup prices](https://docs.digitalocean.com/products/backups/details/pricing/).
- Managed PostgreSQL example lists1 GiB/1 vCPU USD 15.15/month plus the displayed storage terms; HA/sizing/PITR guarantees require their own selected configuration. [Official managed DB prices](https://www.digitalocean.com/pricing/managed-databases).
- AWS example request prices show HTTP API USD 1/million, Lambda USD 0.20/million plus compute, and DynamoDB USD 0.625/million write units in its example. These are **not verified ap-southeast-1 quotations**. Do not apply a regional rate or free-tier credit silently. [API Gateway](https://aws.amazon.com/api-gateway/pricing/), [Lambda](https://aws.amazon.com/lambda/pricing/), [DynamoDB](https://aws.amazon.com/dynamodb/pricing/).
- AWS KMS customer-created key base storage is USD 1/key/month; usage and rotations may add charges. Two keys have USD 2 base before usage. [KMS prices](https://aws.amazon.com/kms/pricing/). Object/request/transfer/storage-class/region details require a priced selection; no fixed S3 rate is asserted here. [S3 prices](https://aws.amazon.com/s3/pricing/).
- Cloud Run's displayed example active rates are USD 0.000024/vCPU-second and USD 0.0000025/GiB-second. One continuously active 1 vCPU/1 GiB instance for 730 hours gives USD 69.642 before requests/free tier/network/DB/worker charges. This is **not a Singapore quote**. [Cloud Run prices](https://cloud.google.com/run/pricing).

The model uses **USD 1 = SGD 1.35 solely as a budgeting assumption**, not a current observed exchange rate. Reprice in selected region/currency/tax treatment at approval. List prices were accessed25October; dynamic calculators, actual availability, account discounts, measured usage and supplier quotations remain unavailable.

## Recommended monthly line items

Machine-readable arithmetic: `ops/tv-series-phase13-20261025/cost-model.json`. All amounts below USD before reserve/FX.

- Controlled app compute:48–48, published8 GiB example; actual capacity unqualified.
- Daily system backup:14.40–14.40, published percentage example; does not replace WAL/base backup.
- Independent retained audit storage/requests:2–8, provisional allowance.
- Security authority HTTPS gateway/Lambda:3–10, provisional regional/compute allowance.
- DynamoDB head/events/read/write/backup:3–10, provisional allowance including transaction overhead, not a promised bill.
- Managed relational DB:0increment in this scenario, because PG16 runs on the controlled host. Optional managed database is priced separately; not a free managed service.
- PostgreSQL base-backup/WAL storage/requests:5–20, provisional50 GiB effective retained backup/WAL assumption, not measured retention/change rate.
- Two protected keys/usage:2–5, base checked, usage provisional.
- Monitoring/alerting:0–10 incremental allowance using shared/built-in checks where feasible; independent health/audit alerts still required.
- Registry retention:5–10, provisional; no free registry retention assumed.
- Network beyond included compute transfer:0–20, provisional; no NAT gateway, paid VPN, private-link or load balancer assumed. Adding them changes this budget.

Subtotal **USD 82.40–155.40**. With10% reserve and planning FX: **SGD 122.36–230.77**, rounded upward to **SGD 125–235**. This is not a hard spending cap at arbitrary usage. Selected encrypted backup/media capacity, WAL volume, request sizes and logs are not measured. A50 GiB assumption can be too small for production media or retention; obtain a manifest before procurement. Logs, database audits, immutable receipts and retained failed operations must be counted.

## Usage assumptions and sensitivity

Assume 500,000 `allowed()` checks/month, two remote head requests each, plus 50,000 mutations with two further prepare/publish requests: approximately 1.1 million authority calls. This is a planning scenario, **not analytics or observed production traffic**; retries and mutation-internal checks can add calls. No free-tier credits are subtracted. Current code performs uncached checks, so static read volume cannot be inferred from sign-in counts alone. WS traffic/revalidation can dominate.

At 50 `allowed()` checks/second continuously, two heads produce **259.2 million remote head calls/month**, before mutations/retries. Public HTTP API example rate alone would imply roughlyUSD259.20 before other components at that illustrative price. The low-volume SGD 125–235 budget is invalid there. Reprice selected-region gateway/Lambda/DynamoDB/S3/KMS/egress with measured requests and latency; an always-on authority may then be cheaper, but requires its own durability design and approval. Do not reduce validation or extend deadlines to fit a price.

## Strategy comparison

1. Existing Windows plus external controls: estimated incremental **SGD 30–140/month** at the same small workload; existing host/internet/electricity/storage bills unknown and unchanged. It does not meet privileged-host enforcement, so it is not the cheapest *acceptable* final option.
2. Separately administered Linux plus recommended hybrid history: **SGD 125–235/month** under the stated assumptions. Lowest reasonable studied complete trust-boundary proposal; not an exhaustive cheapest-provider search. One app VM has no HA guarantee.
3. Managed container platform plus managed PG/Redis, workers, authority/audit and durable media: **SGD 250–600/month provisional**. Continuous WS/worker compute, minimum instances, regional DB/storage/backup and control-plane services must be configured/priced. This envelope is not a capacity-equivalent vendor quote; actual demand/HA may exceed it.

## One-time and optional costs

Implementation/review/independent QA: estimated 50–90 engineering hours for strategy 2, including authority/IAM, custody, agent/spec control and failure tests. A **hypothetical owner budgeting rate SGD 75/hour** gives SGD 3,750–6,750; no supplier/labor quote exists. Temporary synthetic QA infrastructure allowance SGD 10–40 and secure transfer/restore/migration allowance SGD 20–100 are provisional one-time expenses, subject to actual size and separate access approval. Protected-data testing cannot begin merely because a budget exists.

Operational labor roughly 4–8 hours/month, hypothetical SGD 300–600 at the same rate, is excluded from the infrastructure range. Independent custodianship/on-call availability must actually be staffed; using the same unrestricted administrator to save labor invalidates separation. Optional managed PG, HA replica/second host, cross-region copy, paid monitoring/support and larger retained media/WAL are extra. Existing domain/Cloudflare/internet/hardware costs are unknown; no retirement savings were deducted.

Before accurate approval: collect measured authenticated requests/WS duty cycle, region/availability, CPU/RAM profile, DB/WAL/media sizes and retention, encryption/key operations, desired RTO/HA, log volume, transfer, registry size, staff rates and selected provider calculator export. Recalculate FX/taxes/account terms and set billing alerts; no purchase/provisioning is authorized by this estimate.
