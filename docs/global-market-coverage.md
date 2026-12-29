

## Expanded currency, institution and pricing scope (2026-12-29)

The maintained currency universe is defined in `config/market-universe.json`. It explicitly lists Arab-region currencies, European currencies and global majors using ISO-style codes. The registry is metadata, not proof that every currency is convertible, actively traded or available from every provider. New currencies and redenominations must be reviewed against an authoritative ISO 4217 source before activation.

### Currency prices and reference rates
- Display Arab and European currencies against USD and, where supported, against EUR and selected regional bases.
- Show a pair only when the provider actually supports it. A derived cross-rate must be labelled as calculated and include both input rates and their timestamps.
- Distinguish central-bank official rates, ECB/BIS reference rates, indicative market rates, exchange prices, broker quotes and retail bank rates.
- Display bid/ask only when supplied by the source; never manufacture a spread from a single mid-rate.
- For fixed or tightly managed pegs (for example, several Gulf currencies), explain the monetary arrangement and still show the source/time of the observed rate.
- The new `schemas/market-quote.schema.json` defines provider, venue, quote type, observation/receipt timestamps, delay and stale status. It is not yet wired to a live provider.

### Cryptocurrency coverage
- Discover the current supported universe dynamically from an approved provider; a static list is only a seed list.
- Store provider asset ID, ticker, chain and contract address where relevant because tickers can collide.
- Track spot prices, 24-hour change, market capitalization, volume and available historical candles only where the provider supplies those fields and redistribution is allowed.
- Cover stablecoins, DeFi, L1/L2, exchange tokens, tokenized assets and institutional products, but never describe the feed as every token in existence.
- Exchange prices are venue-specific. Aggregate prices only when the aggregation method and provider are documented.

### Central banks and global institutions
The coverage registry includes the Federal Reserve/FOMC, ECB, BIS, IMF, World Bank, and central banks across Arab and European markets. Initial official pages verified during planning include the [Central Bank of Egypt](https://www.cbe.org.eg/en/), [Saudi Central Bank](https://www.sama.gov.sa/en-US/Pages/default.aspx), [Central Bank of the UAE](https://centralbank.ae/en), [ECB RSS directory](https://www.ecb.europa.eu/home/html/rss.sl.html), and [BIS RSS directory](https://www.bis.org/rss). These are verified discovery references, not all activated feed endpoints. Each source must pass endpoint, licence, parser, cadence and failure-mode tests before ingestion.

### Known provider limitations
- ECB reference rates are daily reference observations, not real-time executable quotes.
- BIS exchange-rate statistics are released on a weekly basis for many series and draw on ECB, Federal Reserve and other central-bank inputs; use the stated reference date, not the retrieval time.
- Aggregator free tiers and exchange endpoints have rate, attribution and redistribution constraints. A no-key endpoint is not automatically permission for unrestricted republication.
- No streaming FX feed or complete all-crypto feed is currently connected in this repository.

## Team and audience operations

The newsroom role map, specialist desks and R&D lifecycle are defined in [Teams, Research & Development](teams-and-research-development.md). Audience segments and measurement rules are in [Audience Intelligence & Targeting](audience-intelligence-and-targeting.md). The requested daily editorial target of three Arabic posts and one English post is defined in [Editorial & Distribution Plan](editorial-and-distribution-plan.md). These documents define the operating model; they do not mean that employees, analytics integrations or scheduled publishing are already active.
