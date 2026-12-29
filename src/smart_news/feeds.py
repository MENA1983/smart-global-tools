"""Source-aware RSS/Atom intake. Network access is opt-in per call.

Feed items are always created as pending. A publisher feed is provenance,
not independent confirmation of the claims in an article.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
from html.parser import HTMLParser
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class FeedSource:
    source_id: str
    name: str
    feed_url: str
    language: str
    markets: tuple[str, ...]


SOURCES: dict[str, FeedSource] = {
    "federal_reserve": FeedSource("federal_reserve", "Federal Reserve Board", "https://www.federalreserve.gov/feeds/press_all.xml", "en", ("macro", "forex", "bonds")),
    "federal_reserve_monetary": FeedSource("federal_reserve_monetary", "Federal Reserve Board - Monetary Policy", "https://www.federalreserve.gov/feeds/press_monetary.xml", "en", ("macro", "forex", "bonds")),
    "ecb": FeedSource("ecb", "European Central Bank", "https://www.ecb.europa.eu/rss/press.html", "en", ("macro", "forex", "bonds")),
    "bis_media": FeedSource("bis_media", "Bank for International Settlements - Media Releases", "https://www.bis.org/doclist/all_pressrels.rss", "en", ("macro", "forex", "bonds")),
    "sec": FeedSource("sec", "U.S. Securities and Exchange Commission", "https://www.sec.gov/news/pressreleases.rss", "en", ("equities", "other")),
    "bls_cpi": FeedSource("bls_cpi", "U.S. Bureau of Labor Statistics - CPI", "https://www.bls.gov/feed/cpi.rss", "en", ("macro", "forex", "bonds")),
    "bls_employment": FeedSource("bls_employment", "U.S. Bureau of Labor Statistics - Employment", "https://www.bls.gov/feed/empsit.rss", "en", ("macro", "forex")),
    "bea": FeedSource("bea", "U.S. Bureau of Economic Analysis", "https://apps.bea.gov/rss/rss.xml", "en", ("macro", "equities")),
    "eia": FeedSource("eia", "U.S. Energy Information Administration", "https://www.eia.gov/rss/todayinenergy.xml", "en", ("energy", "commodities")),
}


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def _plain_text(value: str, limit: int = 5000) -> str:
    parser = _TextExtractor()
    try:
        parser.feed(value)
        text = " ".join(" ".join(parser.parts).split())
    except Exception:
        text = " ".join(value.split())
    return text[:limit].strip()


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _child_text(element: ET.Element, *names: str) -> str:
    for wanted in names:
        for child in element.iter():
            if child is element or _local_name(child.tag) != wanted.lower():
                continue
            if child.text and child.text.strip():
                return child.text.strip()
            href = child.attrib.get("href")
            if href:
                return href.strip()
    return ""


def _item_link(element: ET.Element) -> str:
    links = [child for child in element if _local_name(child.tag) == "link"]
    # Atom's default rel is "alternate". Prefer it over self/enclosure links.
    for child in links:
        rel = child.attrib.get("rel", "alternate").strip().lower()
        if rel == "alternate":
            value = (child.attrib.get("href") or child.text or "").strip()
            if value:
                return value
    # RSS 2.0 uses link text and has no rel attribute.
    for child in links:
        if not child.attrib.get("rel"):
            value = (child.attrib.get("href") or child.text or "").strip()
            if value:
                return value
    return ""


def _parse_datetime(value: str) -> datetime | None:
    value = value.strip()
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _valid_https_url(value: str) -> bool:
    if not isinstance(value, str) or len(value) > 2048 or any(ord(ch) < 32 for ch in value):
        return False
    try:
        parsed = urlsplit(value)
        _ = parsed.port
        return parsed.scheme.lower() == "https" and bool(parsed.hostname) and parsed.username is None and parsed.password is None
    except ValueError:
        return False


def parse_feed_xml(source_id: str, xml_bytes: bytes, *, now: datetime | None = None) -> list[dict]:
    """Parse RSS 2.0 or Atom into pending events; never invent missing metadata."""
    source = SOURCES.get(source_id)
    if source is None:
        raise ValueError("unknown source_id")
    if not isinstance(xml_bytes, bytes):
        raise TypeError("xml_bytes must be bytes")
    if len(xml_bytes) > 2_000_000:
        raise ValueError("feed exceeds 2 MB limit")
    if now is not None and (now.tzinfo is None or now.utcoffset() is None):
        raise ValueError("now must be timezone-aware")
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise ValueError("invalid RSS/Atom XML") from exc

    ingested = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    events: list[dict] = []
    for item in root.iter():
        if _local_name(item.tag) not in {"item", "entry"}:
            continue
        title = _child_text(item, "title")
        clean_title = _plain_text(title, 500)
        link = _item_link(item)
        # Prefer the original publication timestamp over a later update timestamp.
        # updated is not a publication timestamp. If a publisher omits
        # pubDate/published, do not relabel a later edit time as publication.
        published_raw = _child_text(item, "pubdate", "published", "issued", "date")
        published = _parse_datetime(published_raw)
        updated_raw = _child_text(item, "updated")
        source_updated = _parse_datetime(updated_raw)
        summary_raw = _child_text(item, "description", "summary", "content", "encoded")
        summary = _plain_text(summary_raw) or clean_title
        if not clean_title or not summary or not _valid_https_url(link) or published is None:
            continue
        fingerprint = sha256((source.source_id + "\n" + link).encode("utf-8")).hexdigest()
        event = {
            "schema_version": "1.0",
            "event_id": fingerprint,
            "source": {"name": source.name, "url": source.feed_url},
            "title": clean_title,
            "summary": summary[:5000],
            "canonical_url": link,
            "published_at": published.isoformat().replace("+00:00", "Z"),
            "ingested_at": ingested.isoformat().replace("+00:00", "Z"),
            "language": source.language,
            "markets": list(source.markets),
            "instruments": [],
            "verification_status": "pending",
            "confidence": None,
            "tags": ["rss", "unverified", "confidence_unassessed"],
        }
        if source_updated is not None:
            event["source_updated_at"] = source_updated.isoformat().replace("+00:00", "Z")
        events.append(event)
    return events


class _SameHostHTTPSRedirectHandler(HTTPRedirectHandler):
    """Reject redirects before urllib contacts a different host or port."""

    def __init__(self, allowed_host: str, allowed_port: int = 443):
        super().__init__()
        self.allowed_host = allowed_host.lower()
        self.allowed_port = allowed_port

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
            or target.hostname.lower() != self.allowed_host
            or target_port != self.allowed_port
            or target.username is not None
            or target.password is not None
        ):
            raise HTTPError(req.full_url, code, "redirect rejected by source host policy", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_source(source_id: str, *, timeout: float = 10.0, max_bytes: int = 2_000_000) -> list[dict]:
    """Fetch one allowlisted feed; redirects must remain on the original HTTPS host."""
    source = SOURCES.get(source_id)
    if source is None:
        raise ValueError("unknown source_id")
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or not 1 <= timeout <= 30:
        raise ValueError("timeout must be between 1 and 30 seconds")
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or not 1024 <= max_bytes <= 2_000_000:
        raise ValueError("max_bytes must be between 1 KB and 2 MB")
    original = urlsplit(source.feed_url)
    original_host = original.hostname
    if original.scheme.lower() != "https" or not original_host or original.username or original.password:
        raise ValueError("configured feed URL is not a safe HTTPS URL")
    original_port = original.port or 443
    request = Request(source.feed_url, headers={
        "User-Agent": "SmartFinancialNewsCell/0.2 (+public RSS reader)",
        "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml",
    })
    try:
        opener = build_opener(_SameHostHTTPSRedirectHandler(original_host, original_port))
        with opener.open(request, timeout=timeout) as response:
            final_url = response.geturl()
            final = urlsplit(final_url)
            if final.scheme.lower() != "https" or final.hostname != original_host:
                raise RuntimeError(f"feed redirect rejected for {source_id}")
            if response.status != 200:
                raise RuntimeError(f"feed returned HTTP {response.status}")
            payload = response.read(max_bytes + 1)
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"feed fetch failed for {source_id}") from exc
    if len(payload) > max_bytes:
        raise ValueError("feed response exceeds configured size limit")
    return parse_feed_xml(source_id, payload)


def fetch_many(source_ids: Iterable[str]) -> dict[str, dict[str, object]]:
    """Fetch each approved source independently; one outage never stops the batch."""
    results: dict[str, dict[str, object]] = {}
    for source_id in source_ids:
        if not isinstance(source_id, str) or source_id not in SOURCES:
            results[str(source_id)] = {"events": [], "error": "unknown source_id"}
            continue
        try:
            results[source_id] = {"events": fetch_source(source_id), "error": None}
        except (RuntimeError, ValueError, TypeError) as exc:
            results[source_id] = {"events": [], "error": str(exc)}
    return results
