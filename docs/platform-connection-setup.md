# Blogger and Facebook Connection Plan

## Current implementation
- Read-only Blogger API v3 client for listing authorized blogs and published posts.
- Read-only Meta Graph API client for listing Pages and their available Page tasks.
- Tokens are injected at runtime and never written to source files.
- API errors are sanitized; response bodies and credentials are not logged.
- Live publishing is fail-closed behind owner approval, editorial review, and an explicit runtime enable flag.
- No OAuth callback server, persistent token vault, live account connection, draft creation, or publishing action is enabled by this module.
- A separate manual GitHub Actions health check exists for the external Worker. It does not expose or modify secrets.

## Blogger — first connection
Official documentation: https://developers.google.com/blogger/docs/3.0

1. Use a Google account with owner or administrator access to the intended Blogger blog.
2. Create or select a Google Cloud project and enable Blogger API v3.
3. Configure the OAuth consent screen and create an OAuth 2.0 Web application client.
4. Add the exact callback URL of the chosen SMART hosting environment. Do not invent a callback URL before hosting is selected.
5. Start with the least-privilege scope: `https://www.googleapis.com/auth/blogger.readonly`.
6. Complete OAuth and test listing the blogs and recent published posts.
7. Only after read-only verification, request broader write scope if the owner separately approves draft creation. Draft creation and publishing must remain separate actions.

## Facebook Page — first connection
Official documentation: https://developers.facebook.com/docs/graph-api/reference/page/feed/

1. Use a Facebook profile with the required Page access/task on the intended Page.
2. Create or select a Meta developer app and configure OAuth.
3. Begin with `pages_show_list` to discover Pages the authorizing person can access.
4. Add `pages_read_engagement` only when required for the approved Page-inspection workflow.
5. Verify returned Page ID, Page name and available Page tasks. Never store or print Page access tokens in logs.
6. Request `pages_manage_posts` only in a later, separately approved publishing phase. Meta may require app review or business verification.

## Runtime and secret handling
A real OAuth connection needs a persistent HTTPS callback endpoint and secure token storage. GitHub Actions is suitable for CI tests, not as a permanent OAuth callback or token vault.

Expected secret names are documented in the existing repository connection workflow and private runtime plan. Never paste credentials into chat or commit them to this public repository. Do not add paid services or a payment method without separate approval.

## Safe acceptance checks
- Blogger read-only OAuth can list authorized blogs and recent published posts.
- Meta read-only OAuth can list only Pages the authorizing profile can access.
- No access token appears in logs, Git history, test output or API error messages.
- No post is created or published during connection verification.
- Live publishing remains disabled by default.
