# Source Verification Policy — Smart Global Markets

## Purpose

Smart is the information and research arm that may supply verified context to the private Mina-Trading-Lab repository. A false headline, stale quote or misleading timestamp can damage both projects. Coverage breadth is secondary to source integrity.

## Source hierarchy

- **Tier A — Primary:** central banks, regulators, statistical agencies, official exchange notices, company investor-relations releases and official filings. These establish what the issuer or authority itself published.
- **Tier B — Independent corroboration:** reputable independent reporting, a separate official authority, audited filing, or independently maintained primary record. Verify ownership and independence; syndicated copies and mirrors do not count as independent.
- **Tier C — Leads only:** social posts, influencer commentary, anonymous channels, aggregators with unclear sourcing, unverified screenshots and scraped headlines. They can create a research task but cannot verify it.
- **Tier D — Blocked:** sources whose terms prohibit automated collection, AI processing or republication without permission, or sources whose identity/provenance cannot be established.

The machine-readable registry is `config/source-registry.json`. Only sources explicitly marked enabled in `src/smart_news/feeds.py` are fetched. A discovery-only source is not silently enabled.

## Verification rules

1. Store the original source URL, publisher, title, publication time, ingestion time, language and market tags.
2. Preserve the original wording separately from summaries, translation and analysis.
3. Validate that the article URL is HTTPS and canonical. Feed redirects must be rejected before following if they change host, scheme, or port. The source host is not proof that every linked claim is true.
4. Do not invent publication timestamps, price values, bid/ask spreads, volume, market cap, or confidence.
5. A primary central-bank release is authoritative for what that bank announced. It does not automatically prove a claim about another institution, a third party, a market reaction or a causal effect.
6. For a material market-moving claim intended for the private trading bridge, require the original primary evidence, independent corroboration from a genuinely separate source/domain, and a human reviewer’s written rationale.
7. An independent article repeating the same wire story or press release is not independent corroboration.
8. When sources conflict, mark the event disputed, retain both versions and timestamps, and do not export it until resolved.
9. When an existing feed item changes at the same canonical URL, preserve the previous and incoming snapshots in revision history and return the current item to pending review. Feed removals and retractions not represented in a retained feed are not yet automatically detected; never imply they are covered.
10. All ingested events begin as `pending`. The scheduled job must never verify, recommend a trade, or publish.

## Price and macro-data integrity

- Label quote type: official reference, indicative, exchange spot, exchange futures, broker, retail or index.
- Keep provider/venue, pair, quote currency, observed_at, received_at, delay and stale status.
- Never merge different venues into a single price without a documented calculation methodology.
- Keep official reference FX separate from streaming or executable prices.
- Keep observation period separate from retrieval timestamp for monthly/quarterly/annual macro series.
- Record revisions and release vintages where providers expose them.
- If a source is delayed, stale, rate-limited or unavailable, show that state. Do not silently substitute a different provider or old quote as current.

## Smart → Mina-Trading-Lab boundary

- The bridge remains read-only and exports only manually verified, schema-valid events.
- Smart may provide factual context, source links and provenance. It must not emit buy/sell instructions, trade direction, position size, stop loss, take profit, order payloads or broker credentials.
- Market analysis and trade decision-making must remain separate systems. The private trading project must independently validate price data and decide whether any analysis is relevant.
- No live trading or broker/account integration belongs in Smart.
- Do not change the bridge schema incompatibly without a versioned contract and consumer tests.

## Copyright and access

- Prefer official feeds and APIs with documented public access.
- Publicly reachable does not mean unrestricted republication. Review provider terms, attribution, caching, retention and redistribution rights.
- Store only the minimum metadata and short factual summaries needed for research until rights are established.
- Do not scrape publisher articles or ingest social content through automated pipelines where terms prohibit it.
- No paid API, trial, account, card or secret is activated without explicit owner approval.

## Release checklist for every new source

- [ ] Official source identity confirmed.
- [ ] Exact endpoint linked from the official publisher's own website or developer docs.
- [ ] Terms and reuse/attribution rules reviewed.
- [ ] Endpoint returns HTTPS and expected content type.
- [ ] Redirects remain within the approved host.
- [ ] Parser handles missing/malformed fields without inventing data.
- [ ] Time zone and publication/observation semantics documented.
- [ ] Rate limits, retry/backoff and outage behavior tested.
- [ ] Test fixture and automated tests added.
- [ ] Live read-only test succeeds in GitHub Actions.
- [ ] Source is added to the allowlist only after all required gates pass.
