# SMART Global Newsroom — Implementation Roadmap

## Phase 0 — Safe, international foundation
- [x] Inspect the current repository and preserve the existing news-event contract.
- [x] Keep the public repository free of credentials and broker execution.
- [x] Build an English-first responsive landing page with Arabic language switching and RTL/LTR direction.
- [ ] Add automated HTML, accessibility and link checks.
- [ ] Define stable locale identifiers and translation ownership before adding more languages.

## Phase 1 — Global website and identity
1. Confirm the final public brand name, page identity, logo and domain strategy. The current SMART label is a working identity, not a trademark clearance.
2. Define the initial supported locales. English is the default; Arabic is the first additional locale.
3. Implement locale-aware routes, metadata, canonical URLs and search indexing without duplicate-content traps.
4. Store all timestamps in UTC; render them in the reader's selected locale/time zone.
5. Format currencies, numbers and dates using locale-aware rules while preserving original source values and units.
6. Choose hosting only after checking free-tier limits, sleep behavior, persistence and no-card requirements.
7. Deploy a preview first; do not switch a public domain until owner approval.

## Phase 2 — News source intake
- Build a source registry with owner, canonical URL, source type, coverage, original language, terms, update cadence and status.
- Start with official primary sources from multiple institutions; add independent sources for corroboration.
- Prefer official RSS/API endpoints and original releases. Aggregators are discovery-only unless independently verified.
- Store raw source metadata separately from normalized events.
- Add retry/backoff, rate limits, deduplication, stale-item detection and source health monitoring.

## Phase 3 — Verification and editorial workflow
- Verify source identity, canonical URLs, timestamps, issuer identity and primary evidence.
- Detect duplicate stories and contradictory values across sources.
- Keep original source text, translated text, AI summary, analysis and editorial copy as separate records.
- Require human review for material financial claims and every public post.
- Maintain corrections, translation versions and update history.
- Preserve the original language and link for every translated item.

## Phase 4 — Multi-model AI and localization
- Use replaceable model adapters; do not hard-code a single provider.
- Compare extracted claims and summaries against the same source packet.
- Require source references for factual claims and flag disagreements for review.
- Translation must preserve names, tickers, units, legal qualifiers and uncertainty; route ambiguous output to a human editor.
- Confirm free access, rate limits, data handling and no mandatory billing before enabling any provider.

## Phase 5 — Distribution
- Facebook Page connector first, then Blogger.
- Use separate credentials and isolated deployment secrets outside this public repository.
- Support draft, preview, approval, publish and audit-log states.
- Add idempotency keys to prevent duplicate posts.
- Keep publishing disabled until explicit owner approval.
- Provide a kill switch and disable a failing connector without stopping news intake.

## Phase 6 — Project operations manager
- Maintain per-project health snapshots: CI, latest commit, open PRs, workflow failures, dependencies, connector status and known risks.
- Classify incidents by severity and affected subsystem.
- Propose fixes with evidence and tests; create isolated branches/PRs.
- Never merge, publish, spend money, alter secrets or execute financial actions without explicit owner authorization.

## First acceptance criteria
- English is the default; Arabic switching correctly updates content and RTL/LTR direction.
- The site clearly distinguishes live content from placeholders.
- No fabricated or unverified market headlines are displayed.
- Existing contract tests continue to pass.
- Public repository contains no credentials or private account data.
- Dates, times, numbers and currencies retain source values and render appropriately by locale.
- Facebook is verified read-only before any publishing permission is enabled.
- A failed connector can be disabled independently and produces an actionable alert.
