"""Read-only availability and basic HTML checks for public Blogger pages."""
from __future__ import annotations

from html.parser import HTMLParser
import json
import sys
import time
import urllib.error
import urllib.request

URLS = (
    "https://smartglobalcalculators.blogspot.com/",
    "https://smartglobalcalculators.blogspot.com/p/calculators-tools.html",
)
TIMEOUT_SECONDS = 20
MAX_BYTES = 2_000_000
USER_AGENT = "SmartGlobalSiteHealth/1.1 (+read-only public availability check)"


class PageMetadataParser(HTMLParser):
    """Extract metadata without assuming HTML attribute order."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.in_title = False
        self.meta_description = ""
        self.robots = ""
        self.canonical = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): (value or "").strip() for key, value in attrs}
        if tag.lower() == "title":
            self.in_title = True
        elif tag.lower() == "meta":
            name = values.get("name", "").lower()
            if name == "description":
                self.meta_description = values.get("content", "")
            elif name == "robots":
                self.robots = values.get("content", "")
        elif tag.lower() == "link" and "canonical" in values.get("rel", "").lower().split():
            self.canonical = values.get("href", "")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)

    def result(self) -> dict[str, str]:
        return {
            "title": " ".join(" ".join(self.title_parts).split()),
            "description": " ".join(self.meta_description.split()),
            "canonical": self.canonical,
            "robots": self.robots,
        }


def parse_metadata(html: str) -> dict[str, str]:
    parser = PageMetadataParser()
    parser.feed(html)
    return parser.result()


def fetch(url: str) -> tuple[int, float, bytes]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read(MAX_BYTES + 1)
            return response.status, time.perf_counter() - started, body
    except urllib.error.HTTPError as exc:
        return exc.code, time.perf_counter() - started, exc.read(512_000)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"{url}: {type(exc).__name__}") from exc


def inspect_page(url: str) -> dict:
    status, elapsed, body = fetch(url)
    failures, warnings = [], []
    # Blogger may throttle cloud-runner requests. A 429 is inconclusive, not
    # evidence that ordinary visitors cannot reach the page.
    if status == 429:
        metadata = {"title": "", "description": "", "canonical": "", "robots": ""}
        warnings.append("http_rate_limited_429_inconclusive")
    else:
        metadata = parse_metadata(body.decode("utf-8", errors="replace"))
        if status != 200:
            failures.append(f"http_status_{status}")
        if not metadata["title"]:
            failures.append("missing_title")
        if not metadata["description"]:
            warnings.append("missing_meta_description")
    if len(body) > MAX_BYTES:
        failures.append("html_exceeded_2mb_inspection_limit")
    if metadata["robots"] and "noindex" in metadata["robots"].lower():
        warnings.append("robots_noindex_present")
    return {
        "url": url, "status": status, "health_state": "inconclusive" if status == 429 else ("healthy" if not failures else "unhealthy"), "elapsed_seconds": round(elapsed, 3),
        "html_bytes": len(body), "title": metadata["title"],
        "description_present": bool(metadata["description"]),
        "canonical": metadata["canonical"], "robots": metadata["robots"],
        "failures": failures, "warnings": warnings,
    }


def main() -> int:
    results = []
    for url in URLS:
        try:
            results.append(inspect_page(url))
        except RuntimeError as exc:
            results.append({"url": url, "failures": [str(exc)], "warnings": []})
    for result in results:
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 1 if any(result["failures"] for result in results) else 0


if __name__ == "__main__":
    sys.exit(main())
