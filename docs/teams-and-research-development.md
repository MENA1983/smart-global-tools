# Smart Global Markets — Teams, Research & Development

## Operating model

Smart is organized as specialist desks coordinated by an editorial director. These are **role definitions and software workstreams inside the repository**, not a claim that human employees or autonomous agents have already been hired or deployed.

### Executive coordination
- Editorial Director / Managing Editor: sets coverage priorities, approves the daily agenda and resolves conflicts.
- Operations & Quality Lead: watches ingestion, CI, source health, duplicates, stale data and incident reports.
- Owner approval remains required for public publishing, spending, credentials, deployment and external account changes.

### Financial news desks
1. **Central Banks & Monetary Policy** — Federal Reserve/FOMC, ECB, BIS, IMF, World Bank, and Arab/European central banks; decisions, speeches, minutes, balance sheets and liquidity.
2. **FX & Currency Research** — Arab, European and global currencies; official/reference versus market quotes; interventions, reserves and convertibility.
3. **Digital Assets** — crypto assets, stablecoins, exchanges, custody, DeFi, ETFs/ETPs, derivatives, security incidents and regulation.
4. **Global Macro & Sovereign Finance** — inflation, GDP, employment, debt, budgets, trade, auctions and country risk.
5. **Companies, Banking & Capital Markets** — earnings, banks, bonds, equities, funds, listings, credit and financial infrastructure.
6. **Commodities & Energy** — gold, metals, oil, gas and agricultural benchmarks.

### Research & Development (R&D) team
- **Data Research:** evaluate primary sources, API documentation, coverage gaps, source cadence and reuse permissions.
- **Data Engineering:** maintain parsers, typed schemas, deduplication, data lineage, quote timestamps and provider failover.
- **Verification Research:** compare independent sources, extract claim-level evidence, flag contradictions and corrections.
- **AI & Language R&D:** test Arabic/English classification, translation fidelity, summarization and entity/ticker extraction against a human-reviewed benchmark.
- **Product R&D:** search, market dashboards, economic calendar, company/institution profiles and reader experience.
- **Growth Experiments:** test headline framing, formats and posting windows using measured audience response; do not optimize for sensationalism.

## Research-to-release workflow

1. Research team proposes a source, dataset, feature or editorial hypothesis.
2. Data team records endpoint, owner, terms, update cadence, limitations and test fixture.
3. Engineering builds an isolated adapter and deterministic tests.
4. Verification checks provenance, duplicates, timestamps, stale behavior and conflicting values.
5. Editorial desk checks the facts and creates Arabic/English versions.
6. Audience Intelligence proposes a segment and format based on evidence.
7. A human editor approves content; the owner separately approves any publishing integration or activation.
8. Results are measured; failed experiments are documented and rolled back.

## R&D acceptance criteria

A feature is not considered complete until it has:
- documented source and lawful reuse/attribution terms;
- a schema and explicit timezone/units;
- tests for valid, missing, stale, duplicate, malformed and rate-limited responses;
- no fabricated values or hidden provider substitution;
- Arabic and English quality checks where language is user-facing;
- a cost and rate-limit check confirming no mandatory paid tier;
- monitoring and a rollback path.

## Weekly research cycle

- Monday: source coverage and macro calendar review.
- Tuesday: crypto/FX market structure and provider coverage.
- Wednesday: audience research and editorial format experiments.
- Thursday: R&D prototype review and regression testing.
- Friday: weekly performance, correction and source-quality report.

No workflow in this document grants permission to publish, spend money, alter secrets or execute trades.
