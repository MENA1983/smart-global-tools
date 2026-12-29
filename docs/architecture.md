# Architecture — Smart Financial News Cell

## Mission
Smart is the information and publishing hub. Mina-Trading-Lab remains the private trading research and paper-trading system. Smart supplies sourced, normalized information; it does not control trading execution.

## Logical modules
1. **Source Registry** — approved source identity, source type, trust policy, allowed markets, and review state.
2. **News Intake** — isolated, replaceable adapters.
3. **Normalization & Deduplication** — canonical URL, stable event ID, timestamps, language, market tags, and duplicate fingerprint.
4. **Verification** — source status, freshness, provenance, and human-review state.
5. **Research & Analysis** — records linked to source event IDs; claims retain evidence and uncertainty.
6. **Manual Editorial Review** — a human decision with reviewer, reason, original URL, independent evidence domain, and immutable review history.
7. **News Data Gateway** — read-only export of verified events and approved analysis summaries to Mina-Trading-Lab.
8. **Editorial & Publishing** — Blogger content management and Facebook/Blogger operations, isolated from ingestion and trading.
9. **Paper-trade journal** — simulated trade records and reports only; no live broker execution.

## Data flow
Approved source -> intake -> normalized event -> verification -> research/analysis -> read-only gateway -> Mina-Trading-Lab research inputs.

Publishing is a separate branch: reviewed editorial item -> quality checks -> explicit publication authorization -> platform connector.

## Trust boundaries
- Smart is public at repository level. Never commit credentials, tokens, personal account data, private trading strategies, or broker data.
- Mina-Trading-Lab remains the authority for private trading logic, risk rules, and paper-trading state.
- The gateway is outbound/read-only from Smart's perspective. No trade command, order schema, broker credential, or execution endpoint belongs here.
- Blogger and Meta credentials are held by an external Cloudflare Worker and GitHub Actions secrets, not in this repository.
- Platform workflows call authenticated Worker endpoints. Draft-creation workflows are manual-only to prevent duplicate content.
- External public publishing remains outside the tested workflow. No public publish or scheduled publish is enabled by these checks.
- All event timestamps are UTC ISO-8601.
- Published analysis must cite underlying event IDs and source URLs.

## Deployment strategy
Start with local deterministic code and GitHub Actions CI. Add a free-tier runtime only after confirming limits, persistence, sleep behavior, and no-cost status. No always-on hosting is assumed.

## Current implementation status
The repository implements the landing page, a versioned news-event contract, validation, an allowlisted RSS/Atom intake layer, and duplicate-safe local SQLite storage, plus read-only export helpers. GitHub Actions has verified an external authenticated Worker health endpoint and exercised one Blogger draft creation and one unpublished Facebook Page post. The Worker is externally hosted; its deployment source is not maintained by this repository.

The RSS/Atom intake, SQLite store, pending-review queue export, and verified-only export are implemented and tested. A scheduled GitHub Actions run successfully fetched 172 events from eight allowlisted feeds; the archive is retained through best-effort cache/artifacts, not production-grade storage. Manual evidence-based editorial review and a verified-only JSON export are implemented. Automated cross-source verification, durable cloud persistence, an API server, platform read-back/edit/delete APIs, and a complete publishing workflow are not yet deployed. See [platform connection status](platform-connection-status.md).
