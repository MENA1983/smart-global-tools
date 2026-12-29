# News Data Contract v1

This contract is the only supported first-stage payload from Smart to Mina-Trading-Lab.

## Required fields
- `schema_version`: currently `1.0`.
- `event_id`: stable non-empty identifier assigned by Smart.
- `source`: source name and canonical source URL.
- `title`, `summary`: concise source-based content.
- `canonical_url`: original article URL.
- `published_at`, `ingested_at`: timezone-aware ISO-8601 timestamps. `published_at` must be the publisher's publication time; an Atom `updated` timestamp is never substituted.
- `source_updated_at`: optional publisher-provided update timestamp, stored separately from publication time.
- `language`: BCP-47-like language tag, e.g. `en` or `ar-EG`.
- `markets`: controlled source/topic classification labels such as `forex`, `equities`, `crypto`, `gold`, `commodities`, `macro`. These are not claims that a specific asset was affected or that a price will move; only assign a narrow category supported by the source.
- `instruments`: optional symbols or instrument names.
- `verification_status`: `pending`, `verified`, or `rejected`.
- `confidence`: nullable. It must remain `null` until a documented and calibrated verification assessment exists. It is never the probability of a price move or market direction.
- `tags`: optional descriptive labels.

## Export policy
Only `verified` records with valid fields, an HTTPS source URL, and an HTTPS canonical article URL are eligible for the Smart-to-Trading bridge. HTTP-only records may remain available for editorial review inside Smart, but are never exported to Trading. A verified decision is recorded through the manual review gate and requires the original article URL plus evidence from at least one independent HTTPS registrable domain. The reviewer, reason, evidence URLs, and UTC decision time are retained in the review log. Pending and rejected records stay in Smart and are not exported. The bridge returns normalized news data only; it never emits orders, position sizing, buy/sell signals, or broker instructions.

## Source revisions and versioning
- If the publisher changes content at the same canonical URL, Smart stores immutable previous/incoming snapshots and resets the current event to `pending`; previously verified content is no longer eligible for bridge export until reviewed again.
- `source_updated_at` is optional and does not replace `published_at`.
- Additive optional fields may be introduced in a compatible minor revision.
- Renaming/removing required fields or changing semantics requires a new major schema version and coordinated consumer update.
- Consumers must reject unsupported major versions and retain the source event ID for auditability.

## Example
See `data/examples/news-event.example.json` and `schemas/news-event.schema.json`.
