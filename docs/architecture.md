# Architecture — Smart Financial News Cell

## Mission
Smart is the information and publishing hub. Mina-Trading-Lab remains the private trading research and paper-trading system. Smart supplies sourced, normalized information; it does not control trading execution.

## Logical modules
1. **Source Registry** — approved source identity, source type, trust policy, allowed markets, and review state.
2. **News Intake** — adapters ingest raw items. Each adapter is isolated and replaceable.
3. **Normalization & Deduplication** — canonical URL, stable event ID, timestamps, language, market tags, and duplicate fingerprint.
4. **Verification** — source status, freshness, provenance, and human-review state.
5. **Research & Analysis** — separate records linked to source event IDs; every claim retains evidence and uncertainty.
6. **News Data Gateway** — read-only export of verified events and approved analysis summaries to Mina-Trading-Lab.
7. **Editorial & Publishing** — Blogger content management and Facebook/Blogger scheduling, isolated from ingestion and trading.
8. **Paper-trade journal** — optional import/display of simulated trade records and reports; no live broker execution.

## Data flow
Approved source -> intake adapter -> normalized event -> verification -> research/analysis -> read-only gateway -> Mina-Trading-Lab research inputs.

Publishing is a separate branch: reviewed editorial item -> quality checks -> explicit publication authorization -> platform connector.

## Trust boundaries
- Smart is public at repository level today. Never commit credentials, tokens, personal account data, private trading strategies, or broker data.
- Mina-Trading-Lab remains the authority for private trading logic, risk rules, and paper-trading state.
- The gateway is outbound/read-only from Smart's perspective. No trade command, order schema, broker credential, or execution endpoint belongs in this contract.
- External connectors remain disabled until separately configured and approved.
- All event timestamps are UTC ISO-8601.
- Every published analysis must cite the underlying event IDs and source URLs.

## Deployment strategy
Start with local deterministic code and GitHub Actions CI. Add a free-tier runtime only after confirming its limits, data persistence, sleep behavior, and no-cost status. No always-on hosting is assumed.

## Current implementation status
The repository currently implements the landing page, a versioned news-event contract, validation, and read-only export helpers. It does not yet run an ingestion service, API server, database, scheduler, or platform integration.
