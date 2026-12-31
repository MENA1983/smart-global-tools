"""Read-only Blogger site and public post-feed monitor.

Only public page/feed metadata is recorded. Post bodies, comments, visitor data,
account credentials, and private dashboard information are never collected.
"""
from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener
import xml.etree.ElementTree as ET

BLOG_HOST = "smartglobalcalculators.blogspot.com"
PAGE_URLS = (
    f"https://{BLOG_HOST}/",
    f"https://{BLOG_HOST}/p/calculators-tools.html",
)
FEED_URL = f"https://{BLOG_HOST}/feeds/posts/default?alt=atom&max-results=50"
TIMEOUT_SECONDS = 20
MAX_PAGE_BYTES = 2_000_000
MAX_FEED_BYTES = 3_000_000
USER_AGENT = "SmartBloggerMonitor/1.0 (+read-only public site monitor)"
ATOM_NS = "{http://www.w3.org/2005/Atom}"


class MetadataParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title_parts: list[str] = []
        self.description = ""
        self.canonical = ""
        self.robots = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): (value or "").strip() for key, value in attrs}
        if tag.lower() == "title":
            self.in_title = True
        elif tag.lower() == "meta":
            name = values.get("name", "").lower()
            if name == "description":
                self.description = values.get("content", "")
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
            "description": " ".join(self.description.split()),
            "canonical": self.canonical,
            "robots": self.robots,
        }


class RedirectPolicyError(RuntimeError):
    """A public endpoint attempted to redirect outside the approved Blogger host."""


class _SameHostHTTPSRedirectHandler(HTTPRedirectHandler):
    """Reject redirects before the monitor contacts a different host or port."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        try:
            target = urlsplit(newurl)
            target_port = target.port or (443 if target.scheme.lower() == "https" else None)
        except ValueError:
            target = None
            target_port = None
        if (
            target is None
            or target.scheme.lower() != "https"
            or target.hostname is None
            or target.hostname.lower() != BLOG_HOST
            or target_port != 443
            or target.username is not None
            or target.password is not None
        ):
            raise HTTPError(req.full_url, code, "redirect rejected by Blogger monitor host policy", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _fetch(url: str, max_bytes: int) -> tuple[int, float, bytes, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/atom+xml,application/xml"})
    started = time.perf_counter()
    try:
        with build_opener(_SameHostHTTPSRedirectHandler()).open(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read(max_bytes + 1)
            final_url = response.geturl()
            status = response.status
    except urllib.error.HTTPError as exc:
        if 300 <= exc.code < 400:
            location = exc.headers.get("Location", "") if exc.headers else ""
            try:
                target_host = urlsplit(location).hostname or "invalid"
            except ValueError:
                target_host = "invalid"
            raise RedirectPolicyError(
                f"{url}: redirect_rejected_by_approved_blog_host (target_host={target_host})"
            ) from None
        body = exc.read(min(max_bytes, 512_000))
        final_url = exc.geturl()
        status = exc.code
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"{url}: {type(exc).__name__}") from None
    elapsed = round(time.perf_counter() - started, 3)
    if len(body) > max_bytes:
        raise RuntimeError(f"{url}: response_exceeded_size_limit")
    if not final_url.startswith(f"https://{BLOG_HOST}/"):
        raise RuntimeError(f"{url}: redirect_left_approved_blog_host")
    return status, elapsed, body, final_url


def inspect_page(url: str) -> dict:
    status, elapsed, body, final_url = _fetch(url, MAX_PAGE_BYTES)
    if not final_url.startswith(f"https://{BLOG_HOST}/"):
        raise RuntimeError(f"{url}: redirect_left_approved_blog_host")
    parser = MetadataParser()
    parser.feed(body.decode("utf-8", errors="replace"))
    metadata = parser.result()
    failures: list[str] = []
    warnings: list[str] = []
    if status == 429:
        health_state = "inconclusive"
        warnings.append("http_rate_limited_429_inconclusive")
    else:
        if status != 200:
            failures.append(f"http_status_{status}")
        if not metadata["title"]:
            failures.append("missing_title")
        if metadata["robots"] and "noindex" in metadata["robots"].lower():
            warnings.append("robots_noindex_present")
        if not metadata["description"]:
            warnings.append("missing_meta_description")
        health_state = "healthy" if not failures else "unhealthy"
    return {
        "url": url,
        "final_url": final_url,
        "status": status,
        "health_state": health_state,
        "elapsed_seconds": elapsed,
        "html_bytes": len(body),
        "title": metadata["title"],
        "description_present": bool(metadata["description"]),
        "canonical": metadata["canonical"],
        "robots": metadata["robots"],
        "failures": failures,
        "warnings": warnings,
    }


def _clean_text(element: ET.Element | None) -> str:
    if element is None:
        return ""
    return " ".join("".join(element.itertext()).split())


def _parse_timestamp(value: str) -> str:
    if not value:
        return ""
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
            return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        except (TypeError, ValueError, OverflowError):
            return ""


def parse_public_posts(xml_text: str, limit: int = 50) -> list[dict[str, str]]:
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 50:
        raise ValueError("limit must be an integer between 1 and 50")
    root = ET.fromstring(xml_text)
    entries = root.findall(f"{ATOM_NS}entry")
    posts: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    for entry in entries[:limit]:
        post_id = _clean_text(entry.find(f"{ATOM_NS}id"))
        title = _clean_text(entry.find(f"{ATOM_NS}title"))
        published = _parse_timestamp(_clean_text(entry.find(f"{ATOM_NS}published")))
        updated = _parse_timestamp(_clean_text(entry.find(f"{ATOM_NS}updated")))
        author = _clean_text(entry.find(f"{ATOM_NS}author/{ATOM_NS}name"))
        link = ""
        for candidate in entry.findall(f"{ATOM_NS}link"):
            if candidate.attrib.get("rel") == "alternate":
                link = candidate.attrib.get("href", "")
                break
        if not post_id or post_id in seen_ids:
            continue
        seen_ids.add(post_id)
        if not link.startswith(f"https://{BLOG_HOST}/"):
            link = ""
        posts.append({
            "post_id": post_id,
            "title": title,
            "url": link,
            "published_at": published,
            "updated_at": updated,
            "author": author,
        })
    return posts


def inspect_posts_feed() -> dict:
    status, elapsed, body, final_url = _fetch(FEED_URL, MAX_FEED_BYTES)
    if not final_url.startswith(f"https://{BLOG_HOST}/"):
        raise RuntimeError(f"{FEED_URL}: redirect_left_approved_blog_host")
    if status == 429:
        return {
            "url": FEED_URL, "final_url": final_url, "status": status,
            "health_state": "inconclusive", "elapsed_seconds": elapsed,
            "posts": [], "post_count": 0,
            "warnings": ["http_rate_limited_429_inconclusive"],
        }
    if status != 200:
        raise RuntimeError(f"{FEED_URL}: http_status_{status}")
    posts = parse_public_posts(body.decode("utf-8", errors="replace"))
    return {
        "url": FEED_URL, "final_url": final_url, "status": status,
        "health_state": "healthy", "elapsed_seconds": elapsed,
        "post_count": len(posts), "posts": posts, "warnings": [],
    }


def build_report() -> dict:
    generated_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    pages = []
    for url in PAGE_URLS:
        try:
            pages.append(inspect_page(url))
        except RedirectPolicyError as exc:
            pages.append({"url": url, "health_state": "inconclusive", "failures": [], "warnings": [str(exc)]})
        except RuntimeError as exc:
            pages.append({"url": url, "health_state": "unhealthy", "failures": [str(exc)], "warnings": []})
    try:
        feed = inspect_posts_feed()
    except RedirectPolicyError as exc:
        feed = {"url": FEED_URL, "health_state": "inconclusive", "post_count": 0, "posts": [], "failures": [], "warnings": [str(exc)]}
    except (RuntimeError, ET.ParseError) as exc:
        feed = {"url": FEED_URL, "health_state": "unhealthy", "post_count": 0, "posts": [], "failures": [str(exc)], "warnings": []}
    unhealthy = any(page.get("health_state") == "unhealthy" for page in pages) or feed.get("health_state") == "unhealthy"
    inconclusive = any(page.get("health_state") == "inconclusive" for page in pages) or feed.get("health_state") == "inconclusive"
    return {
        "generated_at": generated_at,
        "monitor_version": "1.0",
        "overall_state": "unhealthy" if unhealthy else ("inconclusive" if inconclusive else "healthy"),
        "pages": pages,
        "posts_feed": feed,
        "retention_note": "This report contains public post metadata only; GitHub Actions artifact retention is limited to 14 days.",
    }


def main() -> int:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/blogger-monitor-report.json")
    report = build_report()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "generated_at": report["generated_at"],
        "overall_state": report["overall_state"],
        "pages_checked": len(report["pages"]),
        "posts_recorded": report["posts_feed"].get("post_count", 0),
        "report_path": str(output),
    }, ensure_ascii=False, sort_keys=True))
    return 1 if report["overall_state"] == "unhealthy" else 0


if __name__ == "__main__":
    sys.exit(main())
