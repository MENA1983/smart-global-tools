# Smart Financial News Cell — Governance and Teams

## Teams
- Executive project management: priorities, release gates, and incident escalation.
- Site performance and SEO: public availability, HTML metadata, mobile review, indexing and search metrics only when connected.
- Engineering and maintenance: code, tests, dependencies, and rollback.
- Security: least privilege, secret handling, OAuth boundaries, and audit trails.
- Editorial and verification: source comparison, timestamps, corrections, rights, and human review.
- Platform operations: Blogger and Meta integration health, draft lifecycle, idempotency, and publishing checks.
- Research and market data: source attribution, stale-data labeling, and separation of news, prices, and analysis.
- Revenue readiness: site quality and policy checks; no guarantee of AdSense approval or revenue.

## Approval boundaries
| Action | Default |
|---|---|
| Public GET health checks | Allowed |
| Read-only feed ingestion from allowlisted HTTPS sources | Allowed |
| Local SQLite archive and CI tests | Allowed |
| Code changes on isolated branch | Allowed |
| Merge to main | Not automatic |
| Public website changes or deployment | Requires owner approval |
| Public publishing or scheduling | Requires owner approval |
| Secrets, OAuth scopes, or account permissions | Requires owner approval |
| Paid services or subscriptions | Requires owner approval |
| Live trading, orders, or transfers | Prohibited in Smart |

A team document is not evidence of an always-on human or AI agent. Actual monitoring is limited to configured GitHub Actions runs and connected systems that have been explicitly authorized.

## Incident process
1. Record affected URL, timestamp, status, and reproducible evidence.
2. Classify severity and pause only the affected automation if necessary.
3. Preserve the previous state; do not auto-delete content.
4. Prepare a branch and tests.
5. Review security and external side effects.
6. Request owner approval for merge or any external mutation.
7. Record post-fix evidence and rollback instructions.
