# Blogger and Facebook Connection Plan

## Current implementation in this branch

- Read-only Blogger API v3 client for listing authorized blogs and published posts.
- Read-only Meta Graph API client for listing Pages and their available Page tasks.
- Tokens are injected at runtime and never written to source files.
- API errors are sanitized; response bodies and credentials are not logged.
- Live publishing is fail-closed behind owner approval, editorial review, and an explicit runtime enable flag.
- No OAuth callback server, persistent token vault, live account connection, draft creation, or publishing action is enabled yet.

## Blogger — first connection

Official documentation: https://developers.google.com/blogger/docs/3.0

1. Use a Google account with owner or administrator access to the intended Blogger blog.
2. Create or select a Google Cloud project and enable Blogger API v3.
3. Configure the OAuth consent screen and create an OAuth 2.0 Web application client.
4. Add the exact callback URL of the chosen SMART hosting environment. Do not invent a callback URL before hosting is selected.
5. Start with the least-privilege scope: https://www.googleapis.com/auth/blogger.readonly
6. Complete OAuth and test listing the blogs and recent published posts.
7. Only after read-only verification, request the broader scope https://www.googleapis.com/auth/blogger if the owner separately approves Blogger draft creation. Draft creation and publishing must remain separate actions.

The Blogger API supports authenticated post insertion with the isDraft option; publishing a draft is a separate API operation. SMART will not call the publish operation without explicit owner approval.

## Facebook Page — first connection

Official Page Feed API: https://developers.facebook.com/docs/graph-api/reference/page/feed/

1. Use a Facebook profile that has the required Page access/task on the intended Page.
2. Create or select a Meta developer app and configure Facebook Login / OAuth.
3. Begin with pages_show_list to discover Pages the authorizing person can access.
4. Add pages_read_engagement only when required for the approved Page-inspection workflow.
5. Verify the returned Page ID, Page name and available Page tasks. Never store or print Page access tokens in logs.
6. Request pages_manage_posts only in a later, separately approved publishing phase. Meta requires a Page access token and appropriate Page task/permissions to publish to the Page Feed.

Meta may require app review or business verification before permissions can be used beyond app-role/tester access. Approval is controlled by Meta and cannot be assumed.

## Runtime and secret handling

A real OAuth connection needs a persistent HTTPS callback endpoint and secure token storage. GitHub Actions is suitable for CI tests, not as the permanent OAuth callback or token vault.

Expected runtime secret names (names only; never commit values):

- GOOGLE_OAUTH_CLIENT_ID
- GOOGLE_OAUTH_CLIENT_SECRET
- GOOGLE_OAUTH_REFRESH_TOKEN
- META_APP_ID
- META_APP_SECRET
- META_USER_ACCESS_TOKEN

These are planning names, not a request to paste credentials into chat. Do not add them to this public repository. Use a private secret manager in the eventual runtime. Avoid enabling a paid service or adding a payment method without separate approval.

## Required details before account-specific setup

- Blogger blog URL (public URL is sufficient; do not send passwords or tokens).
- Facebook Page URL (not a personal profile URL).
- Confirmation that the Google account owns/administers the blog and the Facebook profile has the required Page access.
- Hosting/callback choice must be agreed before OAuth credentials are created.

## Safe acceptance checks

- Blogger OAuth can list the authorized blogs and recent posts without write scope.
- Meta OAuth can list only Pages the authorizing profile is permitted to manage.
- No access token appears in logs, Git history, test output or API error messages.
- No post is created or published during connection verification.
- Draft creation is a later gated feature; live publishing remains disabled by default.
