# Original editorial strategy

Build an evidence-backed inventory of genuinely authored work before claiming publisher content readiness. Existing `/updates` and `/updates/:slug` support title, summary, author, dates, paragraph body, indexability and reviewed eligibility. Reuse that architecture after review; no new CMS/migration is needed for preparation. Nothing was published.

## Useful movie-only categories

- Weekly release briefings distinguishing confirmed dates, platform-only information, territory and last check.
- Monthly human-curated viewing guides explaining audience/time/language criteria beyond a list of links.
- Regional cinema and genre guides with sourced context and original judgement.
- Platform comparisons with dated regional access/pricing distinctions, not unverified subscription promises.
- Original reviews only from reviewers who watched the film, with author/disclosure/spoiler policy.

These are proposals, not fabricated viewing, quotas or already-published articles. No TV/web-series/anime work or automated publishing.

## Standards and workflow

Commission a concrete reader question; assign author/reviewer; collect primary evidence; distinguish fact/opinion/quotation; verify regional offers/dates and uncertainty; document media/quotation rights; write original analysis instead of rephrased synopses; check readability/accessibility/internal links; human fact/rights/originality review; mobile preview; separately approve publication; maintain corrections and review dates.

Start with one reviewed useful piece weekly if sustainable, plus timely corrections. Quality and real human evidence outrank frequency. Use stable slugs, accurate titles/descriptions, bylines/dates and truthful schema; link relevant movie details/methodology/related articles contextually. Avoid duplicate filter combinations, fabricated ratings and unsupported certainty. Recheck changing availability and mark stale claims.

## Local tooling implemented

`ops/journey-final-readiness-20261023/editorial-review.mjs` checks metadata completeness: author/reviewer, original angle, dated research, HTTPS sources, originality attestation, media-rights category/evidence and viewing confirmation for reviews. Eleven synthetic positive/negative tests pass. The owner template intentionally remains incomplete/draft.

It cannot prove viewing, permission, originality, factual accuracy, legal review or publisher approval. Humans must inspect underlying evidence. It has no database/network/publishing operation; no new route or schema was added.
