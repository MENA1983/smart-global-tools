# SMART — Global Financial & Economic News

**SMART** is a global financial and economic newsroom foundation designed for readers across markets and regions. English is the default product and publishing language; Arabic is supported, and the architecture is intended to accommodate additional languages.

> **Current status:** The repository contains the news-event data contract, baseline validation, a read-only export bridge, CI tests, and an English-first bilingual landing page. Live news intake, editorial CMS, Facebook/Blogger connections, and public deployment are not yet operational.

## Global editorial scope

- Global macroeconomics, inflation, rates, central banks and public policy.
- Equities, listed companies, earnings, filings, mergers and corporate developments.
- FX, currencies and monetary policy.
- Digital assets, crypto markets, exchanges and regulation.
- Gold, precious and industrial metals.
- Energy, oil, gas, power and agricultural commodities.
- Banking, credit, payments, fintech and financial infrastructure.
- Regional coverage across the Americas, Europe, Middle East, Africa and Asia-Pacific.

## International product requirements

- English-first interface and publishing defaults; Arabic is available with RTL layout.
- Locale-aware dates, time zones, number formats and currencies.
- Store original source language and canonical source URL for every item.
- Translation is a derived editorial asset, never a replacement for the original source.
- Keep region, country, market, instrument and topic metadata separate.
- Build locale-aware metadata and SEO without generating duplicate or misleading pages.
- Add further languages only with a reviewed translation and localization workflow.

## Target architecture

1. **Website & Editorial CMS:** responsive global newsroom, market/topic pages, story pages, search and archive.
2. **Source Registry:** official and independent sources, provenance, coverage, language and trust metadata.
3. **News Intake:** replaceable RSS and official API connectors.
4. **Normalization & Deduplication:** canonical URLs, timestamps, locale metadata and duplicate detection.
5. **Verification:** primary-source evidence, corroboration, contradictions, freshness and review state.
6. **AI Research:** replaceable model adapters for research and translation; AI is not a source of truth.
7. **Editorial Workflow:** human review, corrections, version history and explicit approval.
8. **Distribution:** Facebook first, Blogger later, each isolated behind official OAuth and least-privilege permissions.
9. **Read-only Trading Bridge:** approved news and analysis may be exported to Mina-Trading-Lab; no broker secrets or order execution.

## Non-negotiable boundaries

- This is a public repository: never commit API keys, OAuth tokens, passwords or private account data.
- No external publishing before connector review and explicit owner approval.
- No trading, order placement, deposits, withdrawals or broker connectivity in SMART.
- Every factual story must retain its original source, canonical URL and relevant timestamps.
- AI-generated summaries and translations require source checks and editorial review.
- No mandatory paid service or hosting commitment without separate approval.
- Changes remain on feature branches until the owner reviews and approves the pull request.

## Run tests

Requires Python 3.11 or newer:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Project documentation

- [Architecture](docs/architecture.md)
- [News Data Contract](docs/news-data-contract.md)
- [Security & Boundaries](docs/security-and-boundaries.md)
- [Implementation Roadmap](docs/implementation-roadmap.md)

## Implemented vs. planned

**Implemented:** news-event v1 contract, baseline validation, read-only export bridge, CI unit tests, and a static bilingual landing page with English as the default.

**Not implemented yet:** live source connectors, database, API, scheduler, search, editorial CMS, multi-model AI orchestration, Facebook connector, Blogger connector, public hosting and live publishing.
