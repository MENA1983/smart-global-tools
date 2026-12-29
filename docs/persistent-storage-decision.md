# Persistent storage decision — Smart Global Markets

## Decision
Cloudflare D1 is the preferred no-cost candidate for the newsroom's durable event and editorial database because the existing project already uses Cloudflare and D1 provides SQLite-compatible SQL through Workers.

This is a design decision only. No D1 database, Worker binding, API endpoint, token, secret, or deployment has been created or changed by this PR.

## Official Workers Free limits checked 2026-12-29
- Plan price: Workers Free is listed at $0.
- D1 storage: 5 GB total account storage; maximum 500 MB per database.
- Daily usage: 5 million rows read and 100,000 rows written.
- Time Travel: 7 days on Free.
- If daily read/write limits are exceeded, D1 requests fail until the daily reset; stored data is not deleted.

Official references:
- https://developers.cloudflare.com/d1/platform/pricing/
- https://developers.cloudflare.com/d1/platform/limits/
- https://developers.cloudflare.com/changelog/post/2026-09-01-d1-free-tier-limit-enforcement/

## Why not keep GitHub Actions cache as the database?
GitHub Actions cache and workflow artifacts are temporary, branch-scoped/best-effort and retention-limited. They are useful for CI and export handoff, but not the newsroom's permanent event history or editorial audit store.

## Required implementation before D1 can be called active
1. Confirm the user's Cloudflare account is on Workers Free and verify the dashboard does not require a paid upgrade or card for the intended setup. Official pricing confirms a $0 tier; it does not by itself guarantee the account's signup/payment-verification requirements.
2. Add the Worker source and D1 schema/migrations to a versioned repository path so the integration can be audited.
3. Bind D1 to the Worker and expose only authenticated, narrowly scoped ingestion/review endpoints.
4. Use idempotent event IDs and transactional source-revision/audit writes.
5. Keep ingestion and review writes separate; only an explicit human review may mark an event verified.
6. Add scheduled backup/export and restore tests. Seven-day Time Travel is not a substitute for independent backups.
7. Test quota exhaustion, transient failures, retries, concurrency, duplicate submissions, and recovery.
8. Keep the Smart-to-Mina-Trading-Lab interface read-only.

## Hard boundaries
- Do not silently switch to a paid Workers plan.
- Do not create billing, add a card, or upgrade a plan.
- Do not store broker credentials or trading orders in Smart.
- Until the above steps pass, the SQLite Actions cache remains a temporary test archive and the project must not claim durable production storage.
