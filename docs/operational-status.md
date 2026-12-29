# Smart Global Markets — Implementation Status

## Implemented in this branch
- Hardened event validation against malformed types, unsafe URLs, invalid ports, duplicate market labels, and non-finite confidence values.
- RSS/Atom intake prefers Atom alternate article links, requires an actual publication timestamp (it does not relabel Atom updated time as publication), keeps all events pending, and rejects cross-host, non-HTTPS, or port-changing redirects before following them.
- Confidence remains null until a documented assessment exists; a fixed 0.5 value is not treated as measured confidence.
- SQLite now preserves `:memory:` state across operations and closes file-backed connections. Source changes for an existing canonical URL are recorded as immutable before/after revisions; any previous verified/rejected state is reset to pending so stale verified content cannot remain in the bridge export.
- Analysis is keyword-only editorial triage. It classifies topics and urgency but does not infer affected assets/markets from keywords, predict prices, or create trade signals.
- A repeatable ingestion runner writes allowlisted feed items to SQLite.
- A manual review command records reviewer, reason, evidence URLs, decision, and timestamp; verified decisions require the original article plus a second independent HTTPS registrable domain.
- A read-only export command and owner-dispatched workflow produce JSON containing only valid manually verified events.
- Read-only Blogger and Meta API clients are covered by mocked tests; no live OAuth callback, token vault, or account-specific read has been enabled.
- The repository landing-page prototype is now English-first with Arabic switching and RTL/LTR support; it is not deployed to Blogger.
- Ingestion artifacts include a compact pending-review queue with event IDs, source, article URL, publication time, language, and markets.
- GitHub Actions workflows schedule ingestion every six hours and read-only public Blogger health checks daily.
- Site metadata parsing no longer depends on HTML attribute order.
- Added the official BIS media-release RSS endpoint to the allowlist, based on the feed link published in the BIS official RSS directory.
- Added a machine-readable source registry that distinguishes active feeds, discovery-only official pages/data APIs, and market-data candidates requiring terms/live tests.
- Added a strict source verification policy covering primary-source authority, genuinely independent corroboration, stale data, corrections, reuse rights, and the read-only Smart-to-Mina-Trading-Lab boundary.

## Latest source expansion
- Existing allowlist before this change: 8 official US/EU sources.
- New allowlist entry: BIS media releases (`https://www.bis.org/doclist/all_pressrels.rss`).
- The BIS feed is linked by the official BIS RSS directory and passed live ingestion on 2026-12-29. The 9-source batch fetched 178 items with 0 source failures and 0 invalid events; all 178 were duplicates of the existing archive in this run.
- CBE, SAMA and CBUAE official pages are recorded as discovery-only; no unverified HTML scraper or guessed RSS endpoint was added.
- IMF SDMX Central is recorded correctly as data-registry notifications, not general IMF newsroom coverage.
- World Bank WDI is recorded as a structured macro-data API, not a news feed.
- Binance and Kraken public endpoints are only market-data candidates; no crypto price feed is represented as live or connected yet.

## What is not yet complete
1. **Durable production storage:** Actions cache/artifacts are best-effort and retention-limited. They are not a guaranteed database. A persistent database/service requires a deliberate hosting decision and verified free-tier terms.
2. **Independent verification and revisions:** a manual evidence-based review gate exists. Changed source content (such as title or summary) for an existing canonical URL is archived and returned to pending review; publisher update timestamps are stored separately and do not by themselves revoke verification. Automatic detection of feed removals, publisher retractions outside retained feeds, and cross-source claim matching remain unimplemented.
3. **Arabic and regional feeds:** Egyptian and Arab official sources must be validated individually for stable endpoints, licensing, parser behavior and update behavior before inclusion.
4. **Market prices and macro time series:** no live FX or crypto prices are represented as connected. Each provider needs a separate adapter, timestamps, delay labels, licensing review and fixture/live tests.
5. **Mina-Trading-Lab connection:** the export helper is read-only, but no authenticated consumer handshake or end-to-end receipt test has been completed.
6. **Blogger/Meta lifecycle:** current clients are read-only; draft, read-back, idempotency, update and publication lifecycle are not complete.
7. **External Cloudflare Worker source:** it is not in this repository. It must be supplied through an authorized private source or versioned deployment repository before it can be audited or maintained here.
8. **Website analytics:** public HTTP checks do not expose visitors, Search Console impressions, click-through rate, Core Web Vitals or revenue. Those require read-only official integrations and explicit account connection.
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
