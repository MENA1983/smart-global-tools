# Site Monitoring and Analytics

## Current public targets
- Homepage: https://smartglobalcalculators.blogspot.com/
- Tools page: https://smartglobalcalculators.blogspot.com/p/calculators-tools.html
- Public Atom feed: https://smartglobalcalculators.blogspot.com/feeds/posts/default?alt=atom&max-results=50

These are the currently configured Blogger targets. They still represent the existing calculators site and are not proof that the newsroom redesign has been deployed.

## Automated read-only monitoring
The Blogger monitor runs every six hours and records:
- HTTP status and request duration from the GitHub runner.
- HTML size, title, meta description, canonical and robots metadata.
- Up to 50 recent public posts from the Atom feed.
- Post ID, title, public URL, published/updated timestamps, and author when available.

The monitor does not collect post bodies, comments, visitor-level information, private drafts, or account credentials. A 429 response is marked inconclusive/rate-limited, not as proof that the site is down.

Each run uploads a JSON report artifact with 14-day retention. GitHub expires the report automatically. No permanent database or external storage is used for this monitoring log.

## What is not measured
HTTP elapsed time from a cloud runner is not Core Web Vitals and is not a measurement of real-user experience. Public GET checks do not expose traffic, Search Console impressions, click-through rate, indexing coverage, or revenue.

## Metrics requiring official connections
- Google Analytics: users, sessions, engagement and traffic channels.
- Search Console: impressions, clicks, CTR, query and page performance, indexing.
- PageSpeed Insights / CrUX: LCP, INP and CLS where field data exists.
- AdSense: revenue and policy status.

No such metrics may be reported as available until a read-only official integration is connected and verified.

## Cleanup and privacy
Monitoring reports expire after 14 days. Cleanup is limited to GitHub Actions artifacts; it never deletes Blogger posts or pages. No visitor tracking or login is performed.
