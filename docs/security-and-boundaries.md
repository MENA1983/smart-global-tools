# Security and Operating Boundaries

- Repository visibility is public: treat every committed byte as public.
- Never store API keys, Blogger tokens, Meta tokens, broker credentials, or private trading records here.
- Use least-privilege, read-only access for the Smart -> Mina-Trading-Lab information bridge.
- Do not create a route from Smart into broker execution.
- No live trading. Paper Trading only remains the project boundary.
- Blogger/Meta credentials remain in the external Worker and GitHub Actions secrets; never print them in logs or issue comments.
- Platform health and draft-test workflows use authenticated Worker calls. Draft-creation workflows must remain manual-only to avoid duplicate test items.
- Blogger draft endpoint is expected to force `isDraft=true`; validate the returned ID and draft status.
- Facebook `published=false` means the API created an unpublished Page post; it does not by itself prove the item appears in the Page's editorial Drafts interface.
- Do not enable public publishing, scheduling, or cross-posting without separate explicit authorization and a reviewed release process.
- Blogger and Meta API clients in this repository are read-only; they do not create, edit, delete or publish posts.
- The manual review workflow requires a GitHub-dispatched decision and records the authenticated actor; only verified events can be exported to Mina-Trading-Lab.
- Keep raw source text, normalized events, analysis, and editorial copy as separate records with provenance.
- Do not present confidence scores as investment probabilities or guarantees.
- Log connector actions without logging secrets.
- Any future hosting or external service must be confirmed free before activation; no paid plans, trials, or unexpected charges.
