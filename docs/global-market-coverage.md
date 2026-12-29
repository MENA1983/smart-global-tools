# Global Financial Coverage Blueprint

Last reviewed: 2026-12-29

## Product objective

Build Smart Global Markets into a multilingual global financial newsroom and market-information platform. Coverage is global and multi-asset; ingestion is phased and evidence-led. "All currencies" means a maintained currency universe and relevant pairs, not a claim that every currency has a liquid or continuously traded market.

## Editorial desks and coverage

### 1. Digital assets and blockchain
- Major assets: BTC, ETH, BNB, SOL, XRP, ADA, DOGE, TRX, TON, and other assets selected by transparent market-cap/liquidity rules.
- Stablecoins: USD-pegged and non-USD stablecoins; reserves, attestations, depegs, issuer risk, regulation and redemption events.
- Centralized exchanges: listings/delistings, outages, custody, proof-of-reserves disclosures, market structure and enforcement actions.
- Decentralized finance: lending, borrowing, DEXs, liquidity, TVL, liquidations, governance, exploits and protocol upgrades.
- Networks and infrastructure: Bitcoin, Ethereum, Solana, BNB Chain, L2s, bridges, validators, fees, forks and outages.
- Institutional flows: spot/futures ETFs and ETPs, fund flows when sourced, custody, tokenization and institutional adoption.
- Derivatives and risk: open interest, funding rates, basis, liquidations and volatility. Label venue-specific metrics and timestamps.
- Security incidents: hacks, phishing campaigns, exploits and incident responses. Distinguish confirmed disclosures from unverified social claims.

### 2. Foreign exchange and currencies
- Major currencies: USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD and CNY.
- Other developed and emerging currencies: SEK, NOK, DKK, SGD, HKD, KRW, INR, BRL, MXN, ZAR, TRY, RUB and others as data coverage permits.
- Middle East and Africa: EGP, SAR, AED, QAR, KWD, BHD, OMR, JOD, MAD, TND, NGN and other regional currencies.
- Coverage includes central-bank decisions, intervention, reserves, inflation, capital controls, balance of payments, remittances, FX liquidity and official/reference rates.
- Pair universe is metadata-driven (ISO 4217); do not imply every possible cross is liquid or available from every venue.
- Separate official/reference rates, interbank indicative quotes, exchange-traded prices and retail/broker quotes. Show source, venue, observation time and delay status.

### 3. Equities, indices and funds
- Global exchanges and major indices; sector and country indices.
- Company earnings, guidance, filings, dividends, buybacks, mergers, IPOs, bankruptcies and governance.
- ETFs, mutual funds, REITs and fund flows where licensed/available.
- Clearly label exchange, currency, session, delayed/live status and corporate-action adjustments.

### 4. Fixed income, banking and credit
- Sovereign and corporate bonds, yields, curves, auctions, credit spreads and ratings actions.
- Central-bank balance sheets, bank results, capital/liquidity, deposits, lending, defaults and systemic risk.
- Public debt, fiscal deficits, sovereign financing and debt restructurings.

### 5. Commodities and energy
- Gold, silver, platinum, palladium, copper, aluminium and other industrial metals.
- Brent, WTI, natural gas, refined products, coal and electricity markets.
- Agricultural commodities including wheat, corn, soybeans, rice, sugar, coffee and cotton.
- Distinguish spot, futures, benchmark assessments and physical-market quotations.

### 6. Macroeconomics and policy
- Inflation/CPI/PPI, employment, wages, GDP, PMI, retail sales, industrial production, housing, trade, fiscal data and consumer/business confidence.
- Monetary policy, policy rates, minutes, speeches, liquidity operations and forward guidance.
- Global institutions: IMF, World Bank, BIS, OECD, WTO and UN agencies.
- Country-level official statistics and central-bank announcements.

### 7. Geopolitics, regulation and financial infrastructure
- Sanctions, tariffs, conflicts, elections and policy changes only where there is a clear financial/economic relevance.
- Securities, banking, payments, crypto and commodity regulation.
- Exchanges, clearing houses, payment networks, cyber incidents and financial infrastructure outages.

### 8. Egypt and the Arab region
- Central Bank of Egypt, FRA, EGX, Ministry of Finance, CAPMAS, customs/trade and official debt/auction releases.
- GCC central banks and exchanges, plus relevant regulators and statistical agencies across MENA.
- Track EGP and regional FX context without presenting unofficial street quotes as official rates.

## Data architecture: never mix news with quotes

Every record must identify its type:
- `news`: publisher headline, short excerpt, canonical URL, publication timestamp, source and language.
- `market_quote`: instrument, base/quote currency, value, venue/provider, observed_at, received_at, quote type and delay.
- `economic_release`: indicator, geography, period, actual, prior, revised prior, consensus (if licensed), unit, release time and primary source.
- `filing_or_regulatory_notice`: issuer/regulator, filing type, document URL, published time and jurisdiction.
- `research_or_analysis`: author, evidence links, methodology, assumptions, uncertainty and review state.

Do not convert a headline into a price, infer missing numbers, or call a reference rate "live". Store original values and units; preserve provider timestamps and revisions.

## Source tiers

### Tier A: primary/official
- Central banks, finance ministries, statistical agencies, securities regulators, exchanges, company filings, IMF, World Bank, BIS, OECD, EIA and other official statistical publishers.
- Prefer direct official RSS/Atom, APIs, release calendars and downloadable datasets. Verify each endpoint and its reuse terms before enabling it.

### Tier B: market-data venues and aggregators
- Crypto exchange public market-data endpoints (for example, Binance public market-data-only endpoints) are venue-specific, not a global consolidated price.
- Aggregators such as CoinGecko can provide broad asset and exchange coverage; use only within the current plan limits and attribution/redistribution terms.
- For FX and other instruments, use official reference datasets for historical/reference context and a separately licensed/approved provider for streaming or real-time quotes.
- No paid feed is assumed or enabled by this blueprint.

### Tier C: news publishers
- Reputable global and regional financial publishers may be used for discovery and attributed headlines after feed/API rights and terms are checked.
- Publisher RSS or snippets are not permission to republish full articles. Link to the original publisher; retain only permitted metadata/excerpts.
- Social media is a lead, not verification. Do not automatically publish unverified posts as news.

## Verification and editorial controls
1. Every incoming record starts as `pending`.
2. Validate source identity, canonical URL, timestamp, language and record type.
3. For material market-moving claims, seek independent corroboration; prefer primary documents.
4. Keep source statements, confirmed facts, analyst opinion and Smart interpretation separate.
5. Preserve disagreement and uncertainty. Never fabricate a consensus or confidence score.
6. A reviewer records who/what approved the item, when, and which evidence was checked.
7. Corrections append an audit event; do not silently overwrite the historical record.
8. High editorial priority is not a price forecast, trade signal or instruction.

## Search, language and product experience
- Arabic-first interface with English source titles preserved where useful; normalize searchable Arabic and English aliases.
- Search by asset, ticker, currency code, country, institution, company, sector, event type and date.
- Dedicated pages: Crypto, Forex, Equities, Indices, Bonds, Commodities, Economy, Central Banks, Egypt & MENA, Calendar, Analysis.
- Each story page shows publisher, original link, publication time, last checked time, verification state and related instruments.
- Market pages show provider/venue, quote type, time, delay and data-quality status.

## Phased implementation (no public launch implied)
1. **Coverage model and schemas:** add instrument/currency registries and typed event records; retain current RSS intake.
2. **Crypto read-only market data:** evaluate Binance public market-data-only and CoinGecko Demo endpoints; implement rate limits, caching, source attribution and provider-specific timestamps.
3. **FX reference data:** add ECB/BIS/IMF official reference/statistical datasets; mark daily/weekly/monthly cadence clearly. Streaming FX is a separate provider decision.
4. **Official global macro and MENA source registry:** verify direct feeds/APIs and terms before enabling each source.
5. **Multi-source verification and audit log:** reviewer workflow, evidence links, corrections and conflict handling.
6. **Cross-asset search and dashboards:** Arabic-first pages and economic calendar.
7. **Read-only bridge:** expose reviewed news and market data to Mina-Trading-Lab; no order placement or account access.
8. **Public launch review:** separate approval after security, rights, uptime, data-quality and editorial checks.

## Free-tier and licensing guardrails
- Free plans have request, monthly, throughput and redistribution limits; monitor usage and stop safely at limits.
- CoinGecko Demo API currently documents 100 calls/minute and 10,000 calls/month; confirm current plan terms before implementation.
- Binance's public market-data-only endpoints do not require an API key, but their market-data terms still govern use.
- IMF and BIS datasets are official statistical sources; cite the publisher and follow their stated permitted-use terms.
- No API key, paid subscription, credit card, new secret, external deployment or public publishing is authorized by this blueprint.
