# Security and Operating Boundaries

- Repository visibility is public: treat every committed byte as public.
- Never store API keys, Blogger tokens, Meta tokens, broker credentials, account IDs, private strategy logic, or private trading records here.
- Use least-privilege, read-only access for the Smart -> Mina-Trading-Lab information bridge.
- Do not create a route from Smart into broker execution.
- No live trading. Paper Trading only remains the project boundary.
- Do not publish to Blogger or Facebook until a platform connector is reviewed, permissions are confirmed, and an explicit publication authorization is present.
- Keep raw source text, normalized events, analysis, and editorial copy as separate records with provenance.
- Do not present confidence scores as investment probabilities or guarantees.
- Log connector actions without logging secrets.
- Any future hosting or external service must be confirmed free before activation; no paid plans, trials, or unexpected charges.
