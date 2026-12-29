# News Source Registry v1

Last reviewed: 2026-12-29

## Policy

Smart starts with public RSS/Atom feeds from primary institutions and regulators. A feed is a discovery channel, not proof that every claim in an item is correct. Every ingested item is assigned \`verification_status=pending\`; no feed item is automatically promoted to verified.

Store only the headline, short feed-provided summary, canonical article URL, source identity, publication time, ingestion time, and controlled market tags. Do not republish full article text or bypass paywalls. Respect each publisher's terms, robots policy, rate limits, and copyright.

## Enabled source registry

| ID | Publisher | Coverage | Feed |
|---|---|---|---|
| \`federal_reserve\` | Federal Reserve Board | Monetary policy, banking, macro | [Official RSS](https://www.federalreserve.gov/feeds/press_all.xml) |
| \`federal_reserve_monetary\` | Federal Reserve Board | Monetary-policy releases | [Official RSS](https://www.federalreserve.gov/feeds/press_monetary.xml) |
| \`ecb\` | European Central Bank | Press releases and policy | [Official RSS directory](https://www.ecb.europa.eu/home/html/rss.en.html) |
| \`sec\` | U.S. Securities and Exchange Commission | Regulatory releases | [Official RSS](https://www.sec.gov/news/pressreleases.rss) |
| \`bls_cpi\` | U.S. Bureau of Labor Statistics | Consumer prices | [Official RSS](https://www.bls.gov/feed/cpi.rss) |
| \`bls_employment\` | U.S. Bureau of Labor Statistics | Employment data | [Official RSS](https://www.bls.gov/feed/empsit.rss) |
| \`bea\` | U.S. Bureau of Economic Analysis | GDP, income, macro data | [Official RSS](https://apps.bea.gov/rss/rss.xml) |
| \`eia\` | U.S. Energy Information Administration | Energy data and analysis | [Official RSS](https://www.eia.gov/rss/todayinenergy.xml) |

The Federal Reserve publishes an official RSS directory. The ECB documents feeds for press releases, speeches, publications and reference-rate information. These primary feeds are preferred for policy and official-statistics events.

## Secondary media (not enabled yet)

Reuters and AP items can be discovered through Google News query feeds, but those are third-party aggregation results, not direct publisher feeds. They must be clearly attributed and reviewed. Do not use obsolete Reuters \`feeds.reuters.com\` URLs. Commercial feeds and full-text syndication require separate licensing review.

## Verification workflow

1. Ingest the source item as pending.
2. Confirm the canonical publisher URL and original publication time.
3. Check whether the same event is independently corroborated by another primary source or reputable newsroom.
4. Separate confirmed facts from quoted claims, estimates, and analyst opinion.
5. Record conflicting reports and uncertainty; do not silently choose one.
6. Promote to verified only through an explicit review action with evidence.
7. Export verified records only through the read-only Mina-Trading-Lab bridge.

## Limits

- Only preconfigured HTTPS source IDs can be fetched; callers cannot supply arbitrary URLs.
- Per-feed response limit: 2 MB.
- Network timeout: 10 seconds by default, maximum 30 seconds.
- Items without an HTTPS canonical link or timezone-aware publication timestamp are skipped.
- RSS/Atom parsing is tested with local fixtures; live availability and publisher-specific terms still require operational monitoring.
