# Smart → Mina-Trading-Lab read-only bridge setup

## Current behavior
After a human reviewer explicitly verifies an event, the workflow creates a separate artifact containing only `verified-events.json` (14-day retention). If the dispatch secret is configured, it asks the Trading repository to validate that artifact. Pending queues and the SQLite review archive are not included in the bridge artifact.

The receiver validates every event with the strict Smart News v1 reader and creates a short-lived receipt containing event IDs and counts only. It does not write to a broker, account, order, position, or trading API.

## Required GitHub Actions secrets
The bridge remains disabled until the owner adds both secrets below. Never paste tokens into chat, source files, Issues, or logs.

1. In **MENA1983/smart-global-tools** add Actions secret `MINA_TRADING_ACTIONS_TOKEN`.
   - Create a fine-grained personal access token restricted to **MENA1983/Mina-Trading-Lab only**.
   - Grant **Actions: Read and write** on that repository. This is required only to dispatch the named receiver workflow.
2. In **MENA1983/Mina-Trading-Lab** add Actions secret `SMART_ARTIFACT_READ_TOKEN`.
   - Create a separate fine-grained personal access token restricted to **MENA1983/smart-global-tools only**.
   - Grant **Actions: Read-only** on that repository. This is required only to download the 14-day artifact.

Use an expiry date and rotate/revoke either token if it is no longer needed. Do not grant Contents, Administration, Issues, or other permissions.

## Activation and verification
- Without either secret, the workflows fail closed: dispatch or download is skipped and no cross-repository import is claimed.
- After both secrets exist, run one manual review of a real pending event with original and independent evidence.
- Confirm the Smart workflow reports a successful dispatch, then confirm the Trading workflow reports an accepted receipt.
- The artifact and receipt expire after 14 days. No permanent bridge database is created.
- Empty verified exports are valid and mean there is no verified news to import.

## Scope
This bridge is for verified news research intake only. Market labels are classifications, not price direction or trade recommendations. It does not publish content, create signals, place trades, access broker accounts, or change secrets itself.
