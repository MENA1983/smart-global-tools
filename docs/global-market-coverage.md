# Global Financial Coverage

## Coverage principle

Smart aims for broad financial coverage, but a headline is not trustworthy merely because it appears online. The source registry and verification policy govern every connector. See [Source Verification Policy](source-verification-policy.md) and [machine-readable source registry](../config/source-registry.json).

## Official news and institutions

The current RSS allowlist includes official sources from the Federal Reserve, ECB, SEC, U.S. BLS, BEA and EIA. The BIS media-release feed has now been added using the exact feed link published in the [official BIS RSS directory](https://www.bis.org/rss). It passed a live GitHub Actions ingestion test on 2026-12-29 as part of a 9/9 source run with zero invalid events.

The [ECB RSS directory](https://www.bankingsupervision.europa.eu/home/html/rss.en.html) lists official press releases, speeches, statistical releases, publications, legal acts and reference-rate feeds. The [ECB Data Portal](https://www.ecb.europa.eu/stats/accessing-our-data/html/index.sv.html) also exposes an SDMX 2.1 API for structured statistical data.

### Arab central banks
- [Central Bank of Egypt](https://www.cbe.org.eg/en/): official news and FX reference-rate page. The CBE SDDS metadata says website official rates are published on business days at 14:00, excluding Fridays, Saturdays and public holidays. These are reference observations, not streaming prices.
- [Saudi Central Bank](https://sama.gov.sa/en-US/MediaCenter/News/Pages/AllNews.aspx): official news and policy statements.
- [Central Bank of the UAE](https://centralbank.ae/en/): official press releases and financial/monetary statistics.

These Arab central-bank sources are recorded as discovery-only until a stable official endpoint, permitted access method, parser, cadence and live test are approved. Do not scrape or guess their RSS endpoints.

### Global institutions and data
- [IMF SDMX Central RSS](https://sdmxcentral.imf.org/rss.xml) reports registry/data-structure transactions. It is not a general IMF newsroom feed.
- [World Bank Indicators API documentation](https://datahelpdesk.worldbank.org/knowledgebase/articles/898599-indicator-api-queries) documents structured indicator queries such as GDP. It is macroeconomic data, not a news feed.
- [BIS RSS](https://www.bis.org/rss) publishes media releases, research papers and central-bank speeches.

## Currency prices and reference rates

- Display Arab and European currencies against USD and, where supported, against EUR and selected regional bases.
- Show a pair only when the provider actually supports it. A derived cross-rate must be labelled as calculated and include both input rates and their timestamps.
- Distinguish central-bank official rates, ECB/BIS reference rates, indicative market rates, exchange prices, broker quotes and retail bank rates.
- Display bid/ask only when supplied by the source; never manufacture a spread from a single mid-rate.
- For fixed or tightly managed pegs (for example, several Gulf currencies), explain the monetary arrangement and still show the source/time of the observed rate.
- The `schemas/market-quote.schema.json` contract defines provider, venue, quote type, observation/receipt timestamps, delay and stale status. It is not yet wired to a live provider.

## Cryptocurrency coverage

- Discover the current supported universe dynamically from an approved provider; a static list is only a seed list.
- Store provider asset ID, ticker, chain and contract address where relevant because tickers can collide.
- Track spot prices, 24-hour change, market capitalization, volume and historical candles only where the provider supplies those fields and redistribution is allowed.
- Cover stablecoins, DeFi, L1/L2, exchange tokens, tokenized assets and institutional products, but never describe the feed as every token in existence.
- [Binance public Spot API documentation](https://github.com/binance/binance-spot-api-docs/blob/master/rest-api.md) and [Kraken public market-data documentation](https://docs.kraken.com/exchange/guides/general/historical-data) are recorded as candidates only. Their venue-specific quotes must not be presented as a consolidated market price. Terms, attribution, rate limits and live adapter tests are required before activation.

## Provider limitations
- ECB reference rates are daily reference observations, not real-time executable quotes.
- BIS exchange-rate statistics are released on a weekly basis for many series; use the stated observation date, not retrieval time.
- Aggregator free tiers and exchange endpoints have rate, attribution and redistribution constraints. A no-key endpoint is not automatically permission for unrestricted republication.
- No streaming FX feed or complete all-crypto feed is currently connected in this repository.

## Team and audience operations
The newsroom role map, specialist desks and R&D lifecycle are defined in [Teams, Research & Development](teams-and-research-development.md). Audience segments and measurement rules are in [Audience Intelligence & Targeting](audience-intelligence-and-targeting.md). The daily editorial target of three distinct Arabic posts and one English post is defined in [Editorial & Distribution Plan](editorial-and-distribution-plan.md). These documents define the operating model; they do not mean employees, analytics integrations or scheduled publishing are already active.
