# Architecture — Smart Financial News Cell

## Mission
Smart is the information and publishing hub. Mina-Trading-Lab remains the private trading research and paper-trading system. Smart supplies sourced, normalized information; it does not control trading execution.

## Logical modules
1. **Source Registry & News Intake** — approved source identity and replaceable RSS/Atom adapters.
2. **Normalization & Review** — event validation, duplicate detection, source revisions, and human editorial review.
3. **Read-only News Gateway** — verified-only export to Mina-Trading-Lab.
4. **Blogger Site Monitor** — public HTTP checks for the homepage and existing tools page.
5. **Public Posts Monitor** — parses the Blogger Atom feed and records a bounded snapshot of recent post metadata.
6. **Temporary Run Reports** — JSON reports and SQLite working files inside GitHub Actions runs; artifacts expire after 14 days.
7. **Editorial & Publishing** — separate future capability; no write operation is enabled.
8. **Paper-trade journal** — simulated records only; no live broker execution.

## Data flow
Approved feeds -> validation -> human review -> verified-only export -> Mina-Trading-Lab research inputs.

Blogger public pages and Atom feed -> read-only monitor -> sanitized JSON report -> GitHub Actions artifact (14-day retention) -> automatic expiry.

## Trust boundaries
- Smart is public at repository level. Never commit credentials, tokens, personal account data, private trading strategies, or broker data.
- Blogger monitoring uses public GET requests only. It does not log in, access dashboards, collect visitor data, or read private drafts.
- Post snapshots include metadata only; no article body, comments, or media are copied.
- No automated process edits, publishes, schedules, or deletes Blogger posts/pages.
- Temporary reports are not a permanent archive; after artifact expiry the historical snapshot may be unavailable.
- Mina-Trading-Lab remains the authority for private trading logic, risk rules, and paper-trading state.
- The Smart-to-Mina-Trading-Lab gateway is read-only. No trade command, order schema, broker credential, or execution endpoint belongs here.

## Storage and cleanup policy
- No permanent database, D1 binding, or external storage service is part of this plan.
- SQLite is a per-run working file for ingestion/review only.
- Monitoring reports are retained as GitHub Actions artifacts for 14 days.
- GitHub Actions handles artifact expiry automatically. Cleanup never touches public Blogger content.
- Cache/artifact loss is accepted; the monitor is for current health and recent post visibility, not a durable archive.

## Deployment strategy
Use GitHub Actions CI and scheduled read-only checks. No always-on hosting is assumed.

## Current implementation status
The repository implements RSS/Atom ingestion, validation, temporary SQLite working storage, manual evidence-based review, and verified-only export. The Blogger site and public Atom feed monitor is implemented in this branch and is being validated with fixtures and scheduled GitHub Actions. No permanent database is provisioned. No public deployment, publishing, or live trading action is enabled.
