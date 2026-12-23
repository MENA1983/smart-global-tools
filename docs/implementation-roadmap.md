# Smart Newsroom — Implementation Roadmap

## Phase 0 — Safe foundation
- [x] Inspect the current repository and preserve the existing news-event contract.
- [x] Keep the Smart repository free of credentials and broker execution.
- [ ] Complete responsive Arabic newsroom UI and accessibility review.
- [ ] Add automated HTML and link checks where practical.

## Phase 1 — Website and Facebook connection
1. Confirm the final public brand name, page identity, logo, and domain strategy.
2. Choose the deployment target only after checking free-tier limits, sleep behavior, persistence, and no-card requirements.
3. Deploy a preview first; do not switch the public domain until owner approval.
4. Confirm the exact Facebook Page and that the owner has admin/task access.
5. Use Meta's official OAuth flow and least-privilege permissions. Never collect passwords or tokens in chat or commit them to this public repository.
6. Start with read-only page/account diagnostics. Enable draft preparation next. Publishing stays disabled until a separate explicit approval.
7. Record token expiry, granted scopes, last successful sync, API errors, and revocation state without logging secrets.

## Phase 2 — News source intake
- Build a source registry with owner, official URL, source type, coverage, language, update cadence, terms, and status.
- Start with at least two official sources from different institutions, then add independent sources for corroboration.
- Prefer official RSS/API endpoints and original releases. Aggregators are discovery-only unless independently verified.
- Store raw source metadata separately from normalized events.
- Add retry/backoff, rate limits, deduplication, stale-item detection, and source health monitoring.

## Phase 3 — Verification and editorial workflow
- Verify URLs, timestamps, issuer identity, and primary-source evidence.
- Detect duplicate stories and contradictory values across sources.
- Keep article text, AI summary, analysis, and editorial copy as separate records.
- Require human review for material financial claims and every public post.
- Show corrections and update history.

## Phase 4 — Multi-model AI analysis
- Use at least two replaceable model adapters.
- Compare summaries and extracted claims against the same source packet.
- Require source citations for each factual claim and flag disagreements for review.
- Treat model output as an assistant artifact, never as source-of-truth.
- Confirm free access, rate limits, data handling, and no mandatory billing before enabling any provider.

## Phase 5 — Distribution
- Facebook Page connector first, then Blogger.
- Use separate credentials and isolated deployment secrets outside this public repository.
- Support draft, preview, approval, publish, and audit-log states.
- Add idempotency keys to prevent duplicate posts.
- Provide a kill switch and disable a failing connector without stopping news intake.

## Phase 6 — Project operations manager
- Maintain per-project health snapshots: CI, latest commit, open PRs, workflow failures, dependencies, connector status, and known risks.
- Classify incidents by severity and affected subsystem.
- Propose fixes with evidence and tests; create isolated branches/PRs.
- Never merge, publish, spend money, alter secrets, or execute financial actions without the owner's explicit authorization.

## First acceptance criteria
- The website clearly distinguishes live content from placeholders.
- No fabricated or unverified market headlines are displayed.
- Existing contract tests continue to pass.
- Public repository contains no credentials or personal account data.
- Facebook connection is verified read-only before any publishing permission is enabled.
- A failed connector can be disabled independently and produces an actionable alert.
