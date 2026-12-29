"""Read-only availability and basic HTML checks for public Blogger pages.

This does not measure Core Web Vitals, analytics, indexing, or AdSense eligibility.
"""
from __future__ import annotations

import re
import sys
import time
import urllib.error
import urllib.request

URLS = (
    "https://smartglobalcalculators.blogspot.com/",
    "https://smartglobalcalculators.blogspot.com/p/calculators-tools.html",
)
TIMEOUT_SECONDS = 20
USER_AGENT = "SmartGlobalSiteHealth/1.0 (+read-only public availability check)"


def fetch(url: str) -> tuple[int, float, bytes]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read(2_000_001)
            return response.status, time.perf_counter() - started, body
    except urllib.error.HTTPError as exc:
        return exc.code, time.perf_counter() - started, exc.read(512_000)
    except Exception as exc:  # network and TLS failures are reportable health failures
        raise RuntimeError(f"{url}: {type(exc).__name__}: {exc}") from exc


def extract(pattern: str, html: str) -> str:
    match = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
    return re.sub(r"\s+", " ", match.group(1)).strip() if match else ""


def main() -> int:
    failed = False
    for url in URLS:
        try:
            status, elapsed, body = fetch(url)
        except RuntimeError as exc:
            print(f"FAIL {exc}")
            failed = True
            continue

        html = body.decode("utf-8", errors="replace")
        title = extract(r"<title[^>]*>(.*?)</title>", html)
        description = extract(
            r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',
            html,
        )
        canonical = extract(
            r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\'](.*?)["\']',
            html,
        )
        robots = extract(
            r'<meta[^>]+name=["\']robots["\'][^>]+content=["\'](.*?)["\']',
            html,
        )
        print(
            f"{'PASS' if status == 200 else 'FAIL'} {url} "
            f"status={status} elapsed_s={elapsed:.2f} "
            f"html_bytes={len(body)} title_present={bool(title)} "
            f"description_present={bool(description)} "
            f"canonical_present={bool(canonical)} robots={robots or 'unspecified'}"
        )
        if status != 200 or not title:
            failed = True
        if len(body) > 2_000_000:
            print(f"WARN {url}: response exceeded the 2 MB inspection cap")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
