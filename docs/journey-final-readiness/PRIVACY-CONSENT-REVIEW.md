# Privacy and consent review

**Final privacy/legal readiness: UNQUALIFIED.** Scoped local technical preparation passes; no policy was published and no legal approval is claimed. Existing shared candidate notices are proposed operator-reviewed copy, not finalized controller/jurisdiction details.

## Behavior and limitations

Candidate Google loading/events require analytics consent. Manual paths/referrers omit query strings/free text; normal cross-tab withdrawal is handled, and persisted current-tab withdrawal reloads without analytics. Advertising is hard-disabled, including historical grants. Shared static legal HTML fixes the old crawler/browser mismatch locally without a backend deployment or deceptive user-agent treatment.

Failed withdrawal persistence triggers current-document blocking and attempts stale-grant removal. If both storage writes and removal fail, cross-reload durable denial and every other tab cannot be guaranteed. The explicit warning remains accurate; the owner must accept this limitation or commission a separately reviewed design. Renewal/version/retention policy cannot be invented as a technical default.

Production 78 and recovery d53 retain legacy Google loading before analytics consent and consent-controlled AdSense. Rolling back can restore that behavior. Notices saying advertising disabled must not accompany an uncontained legacy bundle. A new CSP/header cannot retroactively shut down scripts in existing tabs or erase vendor data/cookies.

Embeds, images, fonts/preconnects and links need a separate processor/network inventory. GA blocking is not a whole-site zero-third-party guarantee. Browser protections can affect measurements; no claim of anonymous-only or aggregate-only collection is appropriate.

## Jurisdiction assessment for owner/counsel

For an actual Singapore operator, assess applicable accountability/privacy contact, purposes/notification, consent/withdrawal, access/correction, protection, retention, breach handling and overseas-transfer safeguards. Establish operator location and real processing first. Primary references, checked 23 October: [PDPA accountability](https://sso.agc.gov.sg/Act/PDPA2012?ProvIds=pr11-) and [transfer regulations](https://sso.agc.gov.sg/SL/PDPA2012-S63-2021?ProvIds=pr10-). The PDPC obligations webpage returned a JS challenge; its body was not treated as verified or bypassed.

GDPR territorial scope depends on establishment/targeting/monitoring, not citizenship alone: [EDPB guidance](https://www.edpb.europa.eu/sites/default/files/files/file1/edpb_guidelines_3_2018_territorial_scope_after_public_consultation_en_1.pdf). Assess relevant ePrivacy/UK storage rules against actual audiences/activities. [ICO guidance](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guidance-on-the-use-of-storage-and-access-technologies/what-are-storage-and-access-technologies/) addresses cookies, local storage and tags, including circumstances/exceptions/consent. Do not assert identical universal requirements or an unverified analytics exemption.

For applicable US privacy laws, evaluate actual thresholds and sale/sharing/targeted-ad activity, rights notices, vendor obligations and opt-out signals/GPC. [California AG guidance](https://oag.ca.gov/privacy/ccpa) is one authority, not clearance for every state. No broad CMP/GPC compliance is implemented or certified by the inactive candidate.

## Owner review checklist

Provide legal controller/business identity and accountable privacy contact; purposes/data inventory including public contributions; processing choices; processor contracts/transfers; retention/deletion schedule; rights request/identity checks; breach procedure; children/age policy; jurisdiction assessment; consent renewal/version and storage/open-tab policy; future vendor/CMP/sale-sharing disclosures. Review actual commercial permissions/attribution and truthful notices before deployment, then again before live advertising. A test or checkbox is not legal sign-off.
