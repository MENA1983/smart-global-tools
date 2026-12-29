# Daily Market Bulletin and Brand Operations

Last reviewed: 2026-12-29

## Objective
Add a daily, source-attributed market bulletin and a consistent visual/editorial operation across the Smart website, Facebook Page, and Blogger. Mina-Video is a production partner for approved visual assets. This is an implementation specification, not authorization to publish publicly or deploy.

## Daily market board
The daily board should cover:
- Egypt: gold 24K, 21K, 18K, local gold pound; USD/EGP, EUR/EGP, GBP/EGP, SAR/EGP, AED/EGP and other relevant pairs.
- Global FX: DXY where licensed, EUR/USD, USD/JPY, GBP/USD, USD/CHF, USD/CAD, AUD/USD, NZD/USD, USD/CNY and selected emerging-market pairs.
- Digital assets: BTC, ETH and a ranked/liquidity-screened list of major assets; show venue and quote currency.
- Global commodities: gold, silver, Brent, WTI and other key benchmarks.
- Equities/indices: selected major indices and EGX benchmarks where data access permits.

Each quote must include:
- instrument ID and display name;
- numeric value and currency/unit;
- provider and venue/source;
- quote type (official reference, indicative, spot, futures, retail/local-market quote);
- observed timestamp, received timestamp and timezone;
- live/delayed/daily-close status;
- previous comparable value and absolute/percentage change only when both values are available;
- quality state (fresh, stale, unavailable, provider-error).

Never blend official reference rates, bank rates, broker quotes, exchange prices or local retail prices into one unlabeled number. Gold prices must state purity, unit, currency, locality and whether making charges/taxes are excluded. Local Egyptian gold prices need a clearly named source and timestamp; do not calculate or invent a retail quote from an unrelated global feed.

## Daily publishing package (draft-first)
Produce two distinct outputs from one approved data snapshot:
1. Facebook Page post: concise Egyptian Arabic summary, a branded visual, timestamp, source notes and link to the detailed Blogger article.
2. Blogger article/page: full daily table, source/methodology notes, market context, timestamp, update history and disclaimer.

Suggested editorial sequence:
- capture market data from approved providers;
- validate freshness and completeness;
- compare with previous period;
- generate Arabic copy and chart/graphic;
- editorial review of numbers, labels, spelling and sources;
- create an unpublished Facebook draft and Blogger draft;
- verify the returned provider IDs and read back the saved content where supported;
- public publishing only after explicit launch/publishing approval.

If a critical quote is stale or missing, omit it or mark unavailable. Never reuse yesterday's value under a today's heading. If an intraday price changes, append an update time and retain the previous snapshot for audit.

## Editorial and site manager role
Create a defined Site & Brand Manager responsibility (human-supervised automation):
- maintain brand identity, typography, color palette, logos and reusable templates;
- curate home page sections, navigation, featured stories and daily market board;
- maintain Facebook Page cover/profile/featured visual consistency;
- maintain Blogger theme, mobile layout, article templates, labels, archive, SEO metadata and accessibility;
- review page speed, broken links, image alt text, readability and mobile presentation;
- monitor analytics and audience feedback without clickbait, fabricated claims or misleading performance promises;
- maintain a publishing calendar and corrections log.

The role cannot independently change account ownership, access, billing, secrets, or publishing permissions.

## Mina-Video production integration
Mina-Video should provide a separate financial-news visual workflow; it must not modify or disrupt its existing religious-content pipeline.
Inputs: approved market snapshot, editorial brief, source links, aspect ratio and destination.
Outputs: branded social graphic, chart card, short vertical explainer, thumbnail/cover variants, Arabic voiceover/script where approved.
Quality gates: correct numbers/units/timestamps, legible Arabic, source attribution, no fabricated chart points, no misleading visual scale, licensed assets, and human approval.
Keep this integration modular and read-only with respect to Smart's market data. No direct publishing from Mina-Video.

## Brand and asset requirements
Before creating final logos/covers, establish one consistent Smart Global Markets identity:
- Arabic-first name plus English descriptor;
- logo/avatar safe area;
- Facebook cover with mobile-safe text placement;
- Blogger header and favicon;
- social post templates for gold, FX, crypto, macro headlines and breaking news;
- chart template with source/time labels;
- vertical video opening/closing frames and watermark.
Use original or properly licensed visual assets. Do not imitate another publisher's logo or copy their design.

## Automation and controls
- Draft-first default. No unattended public publishing until the owner explicitly approves the launch and schedule.
- Idempotency key per platform + content date + bulletin version to prevent duplicate daily posts.
- Separate data collection, editorial generation, visual rendering, draft creation and publication stages.
- Retry transient read/fetch failures with bounded backoff; do not retry create-post requests blindly.
- Record provider request IDs, content IDs, status, timestamps and correction history; redact credentials.
- If provider data is unavailable, fail closed and notify the owner rather than fabricate.
- Monitor free-tier quotas and terms; stop safely at limits. No paid API, new secret, credit card, public deployment or account permission change is implied by this plan.

## Acceptance criteria before launch
1. Gold and FX quote sources are identified and terms reviewed.
2. Freshness and stale-data tests pass.
3. Every displayed number has a source, unit and timestamp.
4. Daily bulletin has Arabic copy and a detailed Blogger version generated from the same snapshot.
5. Facebook/Blogger draft creation is idempotent and read-back verified where supported.
6. Mina-Video produces sample assets in a separate financial workflow without touching religious workflows.
7. Mobile visual QA passes for Facebook and Blogger.
8. Owner reviews a sample full daily bulletin and explicitly approves public scheduling.
