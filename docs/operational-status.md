# Smart Global Markets — Implementation Status

## Implemented in this branch
- Hardened event validation against malformed types, unsafe URLs, invalid ports, duplicate market labels, and non-finite confidence values.
- RSS/Atom intake prefers Atom alternate article links, requires timezone-aware publication dates, keeps all events pending, and rejects redirects to a different host.
- Confidence remains null until a documented assessment exists; a fixed 0.5 value is not treated as measured confidence.
- SQLite now preserves `:memory:` state across operations and closes file-backed connections.
- Analysis tolerates malformed market metadata and remains explicitly non-predictive.
- A repeatable ingestion runner writes allowlisted feed items to SQLite.
- A manual review command records reviewer, reason, evidence URLs, decision, and timestamp; verified decisions require the original article plus a second independent HTTPS registrable domain.
- A read-only export command and owner-dispatched workflow produce JSON containing only valid manually verified events.
- Read-only Blogger and Meta API clients are covered by mocked tests; no live OAuth callback, token vault, or account-specific read has been enabled.
- The repository landing-page prototype is now English-first with Arabic switching and RTL/LTR support; it is not deployed to Blogger.
- Ingestion artifacts include a compact pending-review queue with event IDs, source, article URL, publication time, language, and markets.
- GitHub Actions workflows schedule ingestion every six hours and read-only public Blogger health checks daily.
- Site metadata parsing no longer depends on HTML attribute order.

## What is not yet complete
1. **Durable production storage:** Actions cache/artifacts are best-effort and retention-limited. They are not a guaranteed database. A persistent database/service requires a deliberate hosting decision and verified free-tier terms.
2. **Independent verification:** a manual evidence-based review gate now exists. Automated cross-source claim matching and corrections tracking remain unimplemented; all new feed items remain pending until a human dispatches a review.
3. **Arabic and regional feeds:** the current registry is primarily official US/EU English sources. Egyptian and Arab official sources must be validated individually for stable feeds, licensing, and update behavior before inclusion.
4. **Market prices and macro time series:** no live prices are represented as connected. Each provider needs a separate adapter, timestamps, delay labels, licensing review, and fixture tests.
5. **Mina-Trading-Lab connection:** the export helper is read-only, but no authenticated consumer handshake or end-to-end receipt test has been completed.
6. **Blogger/Meta lifecycle:** current evidence covers health checks and one draft/unpublished create operation. Read-back, idempotency, update, delete, and audit lifecycle are not complete.
7. **External Cloudflare Worker source:** it is not in this repository. It must be supplied through an authorized private source or versioned deployment repository before it can be audited or maintained here.
8. **Website analytics:** public HTTP checks do not expose visitors, Search Console impressions, click-through rate, Core Web Vitals, or revenue. Those require read-only official integrations and explicit account connection.
9. **Production newsroom interface:** the public Blogger site still needs a separately approved content and theme migration. This branch does not publish or alter the public site.
10. **Paper-trading journal:** not implemented; live trading remains outside Smart.

## Acceptance gates
- All unit tests pass in GitHub Actions.
- Feed ingestion workflow completes at least one real scheduled/manual run and produces a sanitized report and archive artifact.
- Site health workflow completes without presenting HTTP timing as Core Web Vitals.
- Verification workflow has evidence and human approval states before any item can be exported.
- Platform lifecycle tests prove read-back and idempotency before update/delete support.
- Mina bridge test proves the private consumer receives only valid verified events and cannot issue trade commands.
- Public deployment, publishing, paid services, secrets changes, and real-money actions remain disabled until explicitly authorized.

## Data retention warning
The scheduled workflow restores/saves a best-effort GitHub Actions cache and uploads a per-run archive artifact with a 14-day retention. Cache eviction or artifact expiry can remove this history. Do not use it as the sole permanent newsroom database.
