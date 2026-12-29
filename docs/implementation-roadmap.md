# SMART Global Newsroom — Implementation Roadmap

## Phase 0 — Safe foundation
- [x] Preserve the existing news-event contract.
- [x] Keep credentials and broker execution out of this public repository.
- [x] Build an English-first responsive landing-page prototype with Arabic switching and RTL/LTR direction.
- [x] Add RSS/Atom ingestion, validation, SQLite archive, and deterministic tests.
- [x] Add manual editorial review, evidence logging, and verified-only export.
- [ ] Add automated HTML accessibility and link checks.

## Phase 1 — Global identity and website
1. Confirm final public brand, page identity, logo and domain strategy.
2. English remains the default; Arabic is the first additional locale.
3. Implement locale-aware routes, metadata, canonical URLs and search indexing.
4. Store timestamps in UTC; render them in the reader's selected locale/time zone.
5. Format currencies, numbers and dates by locale while preserving original source values and units.
6. Choose hosting only after checking free-tier limits, persistence, sleep behavior and no-card requirements.
7. Deploy a preview first; do not switch a public domain without owner approval.

## Phase 2 — News intake and verification
- Expand the source registry with official Egyptian and Arab primary sources after validating stable feeds, licensing and update behavior.
- Add independent source corroboration, claim-level comparison, corrections and source-health history.
- Keep raw source metadata, normalized events, translation, AI summary, analysis and editorial copy as separate records.
- Require human review for material financial claims and every public post.

## Phase 3 — Analysis and localization
- Use replaceable model adapters; do not hard-code one provider.
- Compare extracted claims and summaries against the same source packet.
- Require source references for factual claims and flag disagreements.
- Translation must preserve names, tickers, units, legal qualifiers and uncertainty.
- Confirm free access, rate limits, data handling and no mandatory billing before enabling any provider.

## Phase 4 — Distribution and site management
- Verify Blogger and Meta accounts read-only first.
- Add draft, preview, approval, publish and audit-log states only after explicit owner approval.
- Add idempotency keys to prevent duplicate posts.
- Keep publishing disabled until explicit owner approval.
- Provide a kill switch and disable a failing connector without stopping news intake.

## Phase 5 — Analytics and growth
- Connect Google Analytics and Search Console using read-only access only after account authorization.
- Add PageSpeed/CrUX metrics and distinguish lab measurements from field data.
- Build daily, weekly and monthly reports.
- Do not report traffic, rankings, Core Web Vitals or revenue without source data.

## Phase 6 — Mina-Trading-Lab bridge
- Export only valid, manually verified events.
- Test receipt and schema compatibility with the private consumer.
- Keep the bridge read-only; no order, position, broker credential or execution endpoint belongs here.

## Phase 7 — Project operations
- Track CI, latest commit, open PRs, workflow failures, dependencies, connector status and known risks.
- Classify incidents by severity.
- Propose fixes with evidence and tests on isolated branches.
- Never merge, publish, spend money, alter secrets or execute financial actions without explicit owner authorization.
