# Site Performance and Analytics

## Current public targets
- Homepage: https://smartglobalcalculators.blogspot.com/
- Tools page: https://smartglobalcalculators.blogspot.com/p/calculators-tools.html

These are the currently configured Blogger targets. They still represent the existing public site and are not proof that the newsroom redesign has been deployed.

## Available automated checks
The read-only GitHub Actions workflow measures:
- HTTP response status.
- Request elapsed time from the runner.
- HTML response size.
- Page title.
- Meta description presence.
- Canonical and robots metadata.
- Basic warnings for missing description or noindex.

HTTP elapsed time is not Core Web Vitals and is not a measurement of real user experience. HTTP 429 from Blogger is reported as inconclusive/rate-limited, not as proof that the public site is down.

## Metrics requiring official connections
- Google Analytics: users, sessions, engagement and traffic channels.
- Search Console: impressions, clicks, CTR, query and page performance, indexing.
- PageSpeed Insights / CrUX: LCP, INP and CLS where field data exists.
- AdSense: revenue and policy status.

No such metrics may be reported as available until a read-only official integration is connected and verified. Do not invent traffic, rankings, revenue or performance improvements.

## Reporting cadence
- Daily: public availability and basic HTML health.
- Weekly: manual mobile review, broken links and content/SEO spot checks.
- Monthly: trend analysis from connected Analytics, Search Console and PageSpeed data.

## Privacy
Public GET checks do not log in or inspect visitor-level data. Analytics integrations require approved read-only access and privacy review.
