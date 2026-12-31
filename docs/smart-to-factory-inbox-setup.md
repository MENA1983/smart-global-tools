# Smart News → Private Factory Inbox Setup

This bridge transfers only the verified-only artifact created after a human
news-review decision. The Factory receiver stores events in a private inbox;
it does not generate content or publish.

## Required secrets

After the receiver workflow is merged into the Factory default branch:

1. In this repository, create the Actions secret `FACTORY_ACTIONS_TOKEN`.
   Use a fine-grained token restricted to
   `MENA1983/ai-viral-content-factory` with **Actions: write** permission.
   It is used only to dispatch the receiver workflow.
2. In the private Factory repository, create the Actions secret
   `SMART_ARTIFACT_READ_TOKEN`. Use a separate fine-grained token restricted
   to `MENA1983/smart-global-tools` with **Actions: read-only** permission.
   It is used only to download the exact artifact ID and source run ID.
3. Do not reuse the trading token for this bridge. Keep tokens separate and
   never add them to source code, issue comments, workflow output, or chat.

## Transfer behavior

- The source manual-review workflow exports verified events only.
- The Factory receiver validates the repository, run ID, artifact ID, schema,
  event verification status, duplicate IDs, HTTPS provenance, and timestamps.
- The Factory receiver writes records to a private branch.
- New Factory records remain `factory_review_status=pending` and
  `rights_status=unknown`.
- Re-importing an identical event is idempotent. A changed event with the same
  ID is rejected for manual reconciliation.
- No AI generation, Mina-Video dispatch, channel routing, or public publishing
  occurs during transfer.

The cross-repository dispatch is optional and remains skipped until the
`FACTORY_ACTIONS_TOKEN` secret is configured. The receiver must be present on
the Factory default branch before GitHub will accept workflow_dispatch calls.
