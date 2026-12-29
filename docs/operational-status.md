# Smart Global Markets — Implementation Status

## Implemented in this branch
- Hardened event validation, RSS/Atom parsing, redirect checks, duplicate handling, and source-revision review invalidation.
- Analysis is keyword-only editorial triage; it does not infer affected markets, price direction, or trading signals.
- RSS/Atom ingestion, manual evidence-based review, and verified-only JSON export are implemented and tested.
- Read-only Blogger and Meta API clients are covered by mocked tests; no live OAuth callback or token vault is enabled.
- Added `scripts/blogger_monitor.py` to inspect the public Blogger homepage and tools page, plus the public Atom feed.
- The Blogger monitor records at most 50 public post metadata entries per run: post ID, title, canonical Blogger URL, published/updated timestamps, and author when present. It never stores post body text, comments, visitor information, or credentials.
- The monitor runs every six hours through GitHub Actions and uploads one JSON report artifact per run with a 14-day retention. GitHub expires these artifacts automatically; no permanent monitoring database is used.
- Monitor tests cover Atom parsing, UTC timestamp normalization, bounded result count, external post URL rejection, and page metadata extraction.
- The repository landing-page prototype is English-first with Arabic switching and RTL/LTR support; it is not deployed to Blogger.
- The official BIS media-release RSS endpoint is active; CBE, SAMA, and CBUAE remain discovery-only.
- Source registry and verification policy distinguish active feeds, discovery-only references, market-data candidates, and human review requirements.

## Monitoring behavior and cleanup
- Public checks are read-only HTTP GET requests.
- Current targets are the Blogger homepage, the existing calculators/tools page, and the public Atom posts feed.
- A 429 response is inconclusive/rate-limited, not proof that the site is down.
- Each run produces a bounded report artifact. Artifact retention is 14 days; expiry is handled by GitHub Actions and does not delete Blogger content.
- No workflow has permission to edit or delete Blogger pages/posts.
- No persistent database or Cloudflare D1 resource is planned or provisioned.

## What is not yet complete
1. **Post-change alerting:** monitoring reports status and post snapshots, but notifications to email/Telegram or automatic incident tickets are not connected.
2. **Post history beyond 14 days:** intentionally not retained. A longer historical archive would require a separate owner-approved retention decision.
3. **Arabic and regional feeds:** Egyptian and Arab official sources need stable endpoints, terms, parser behavior, and live tests before activation.
4. **Market prices and macro time series:** no live FX or crypto prices are represented as connected.
5. **Mina-Trading-Lab connection:** verified-only export exists, but no authenticated consumer handshake or end-to-end receipt test is complete.
6. **Blogger/Meta account lifecycle:** live account OAuth, draft, read-back, idempotency, update, delete, and publishing are not enabled.
7. **Website analytics:** public HTTP checks do not expose visitors, Search Console impressions, CTR, Core Web Vitals, or revenue. These require explicit read-only official integrations.
8. **Production newsroom interface:** the public Blogger site remains the existing calculators site; no theme or content migration has been deployed.
9. **Paper-trading journal:** not implemented; live trading remains outside Smart.

## Acceptance gates
- All unit tests pass in GitHub Actions.
- News ingestion produces a sanitized report and short-lived archive artifact.
- Blogger monitor checks the two public pages and the Atom posts feed, and uploads a 14-day report artifact.
- No monitoring or cleanup job modifies or deletes public Blogger content.
- Mina bridge test proves the private consumer receives only valid verified events and cannot issue trade commands.
- Public deployment, publishing, paid services, secrets changes, and real-money actions remain disabled until explicitly authorized.

## Retention limits
- Blogger monitoring snapshots: 14-day GitHub Actions artifact retention.
- News ingestion/review archive: temporary GitHub Actions cache/artifacts only; not a permanent database.
- When temporary artifacts expire or cache entries are evicted, their history may no longer be recoverable. This is intentional under the no-permanent-storage approach.
