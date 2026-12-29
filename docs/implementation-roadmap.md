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

## Phase 2 — Global news source expansion
- Expand the official source registry across Federal Reserve/FOMC, ECB, BIS, IMF, World Bank, Egyptian and Arab central banks, European central banks, regulators, exchanges and statistical offices.
- Verify each exact endpoint, feed format, terms, cadence and redirect behavior before enabling it in ingestion.
- Add independent source corroboration, claim-level comparison, corrections and source-health history.
- Keep raw source metadata, normalized events, translation, AI summary, analysis and editorial copy as separate records.
- Require human review for material financial claims and every public post.

## Phase 3 — Multi-asset data and pricing
- [x] Define a metadata universe for Arab, European and global currencies plus a dynamic crypto coverage policy.
- [x] Define a provenance-aware market quote schema with provider, quote type, timestamps and stale/delayed state.
- [ ] Implement crypto read-only market-data adapters with dynamic asset discovery, rate-limit handling, caching and attribution.
- [ ] Implement official FX reference-rate adapters (ECB/BIS/IMF where applicable) and distinguish daily/weekly observations from streaming prices.
- [ ] Add an approved no-cost market FX source only after terms, pair coverage and update cadence are tested; do not imply live rates from reference datasets.
- [ ] Add economic releases and an economic calendar with actual/prior/revised values and source timestamps.

## Phase 4 — Analysis, R&D and localization
- Use replaceable model adapters; do not hard-code one provider.
- Establish the R&D team workflow for source research, data engineering, verification, Arabic/English quality benchmarks and product experiments.
- Compare extracted claims and summaries against the same source packet.
- Require source references for factual claims and flag disagreements.
- Translation must preserve names, tickers, units, legal qualifiers and uncertainty.
- Confirm free access, rate limits, data handling and no mandatory billing before enabling any provider.

## Phase 5 — Audience intelligence and editorial production
- Use audience segments for executives/business owners, CFOs/treasurers, economists/researchers, investors/analysts, banking/fintech professionals and MENA SMEs.
- Measure aggregate engagement only after read-only analytics access is authorized and tested.
- Daily target: three distinct Arabic posts and one English post; lower the count when verified news does not justify four useful items.
- Test formats and headlines without clickbait; log sample size, baseline, period and uncertainty.

## Phase 6 — Distribution and site management
- Verify Blogger and Meta accounts read-only first.
- Add draft, preview, approval, publish and audit-log states only after explicit owner approval.
- Add idempotency keys to prevent duplicate posts.
- Keep publishing disabled until explicit owner approval.
- Provide a kill switch and disable a failing connector without stopping news intake.

## Phase 7 — Analytics and growth
- Connect Google Analytics and Search Console using read-only access only after account authorization.
- Add PageSpeed/CrUX metrics and distinguish lab measurements from field data.
- Build daily, weekly and monthly reports.
- Do not report traffic, rankings, Core Web Vitals or revenue without source data.

## Phase 8 — Mina-Trading-Lab bridge
- Export only valid, manually verified events and provenance-labelled market data.
- Test receipt and schema compatibility with the private consumer.
- Keep the bridge read-only; no order, position, broker credential or execution endpoint belongs here.

## Phase 9 — Project operations
- Track CI, latest commit, open PRs, workflow failures, dependencies, connector status and known risks.
- Classify incidents by severity.
- Propose fixes with evidence and tests on isolated branches.
- Never merge, publish, spend money, alter secrets or execute financial actions without explicit owner authorization.
