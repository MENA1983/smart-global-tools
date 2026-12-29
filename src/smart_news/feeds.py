"""Source-aware RSS/Atom intake. Network access is opt-in per call.

Feed items are always created as pending. A reputable publisher feed is provenance,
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
from urllib.request import Request, urlopen
import re
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class FeedSource:
    source_id: str
    name: str
    feed_url: str
    language: str
    markets: tuple[str, ...]


SOURCES: dict[str, FeedSource] = {
    "federal_reserve": FeedSource(
        "federal_reserve", "Federal Reserve Board",
        "https://www.federalreserve.gov/feeds/press_all.xml", "en", ("macro", "forex", "bonds")
    ),
    "federal_reserve_monetary": FeedSource(
        "federal_reserve_monetary", "Federal Reserve Board - Monetary Policy",
        "https://www.federalreserve.gov/feeds/press_monetary.xml", "en", ("macro", "forex", "bonds")
    ),
    "ecb": FeedSource(
        "ecb", "European Central Bank",
        "https://www.ecb.europa.eu/rss/press.html", "en", ("macro", "forex", "bonds")
    ),
    "sec": FeedSource(
        "sec", "U.S. Securities and Exchange Commission",
        "https://www.sec.gov/news/pressreleases.rss", "en", ("equities", "other")
    ),
    "bls_cpi": FeedSource(
        "bls_cpi", "U.S. Bureau of Labor Statistics - CPI",
        "https://www.bls.gov/feed/cpi.rss", "en", ("macro", "forex", "bonds")
    ),
    "bls_employment": FeedSource(
        "bls_employment", "U.S. Bureau of Labor Statistics - Employment",
        "https://www.bls.gov/feed/empsit.rss", "en", ("macro", "forex")
    ),
    "bea": FeedSource(
        "bea", "U.S. Bureau of Economic Analysis",
        "https://apps.bea.gov/rss/rss.xml", "en", ("macro", "equities")
    ),
    "eia": FeedSource(
        "eia", "U.S. Energy Information Administration",
        "https://www.eia.gov/rss/todayinenergy.xml", "en", ("energy", "commodities")
    ),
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
    wanted = {name.lower() for name in names}
    for child in element.iter():
        if child is element:
            continue
        if _local_name(child.tag) in wanted:
            if child.text and child.text.strip():
                return child.text.strip()
            href = child.attrib.get("href")
            if href:
                return href.strip()
    return ""


def _item_link(element: ET.Element) -> str:
    for child in element:
        if _local_name(child.tag) == "link":
            href = child.attrib.get("href")
            value = (href or child.text or "").strip()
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
    return value.startswith("https://") and len(value) <= 2048


def parse_feed_xml(source_id: str, xml_bytes: bytes, *, now: datetime | None = None) -> list[dict]:
    """Parse an RSS 2.0 or Atom feed into pending Smart events.

    Items without a canonical HTTPS link or timezone-aware publication date are
    skipped rather than assigned invented metadata.
    """
    source = SOURCES.get(source_id)
    if source is None:
        raise ValueError("unknown source_id")
    if len(xml_bytes) > 2_000_000:
        raise ValueError("feed exceeds 2 MB limit")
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
        link = _item_link(item)
        published_raw = _child_text(item, "pubdate", "published", "updated", "date")
        published = _parse_datetime(published_raw)
        summary_raw = _child_text(item, "description", "summary", "content", "encoded")
        summary = _plain_text(summary_raw) or title
        if not title or not _valid_https_url(link) or published is None:
            continue
        fingerprint = sha256((source.source_id + "\n" + link).encode("utf-8")).hexdigest()
        events.append({
            "schema_version": "1.0",
            "event_id": fingerprint,
            "source": {"name": source.name, "url": source.feed_url},
            "title": _plain_text(title, 500),
            "summary": summary[:5000],
            "canonical_url": link,
            "published_at": published.isoformat().replace("+00:00", "Z"),
            "ingested_at": ingested.isoformat().replace("+00:00", "Z"),
            "language": source.language,
            "markets": list(source.markets),
            "instruments": [],
            "verification_status": "pending",
            "confidence": 0.5,
            "tags": ["rss", "unverified"],
        })
    return events


def fetch_source(source_id: str, *, timeout: float = 10.0, max_bytes: int = 2_000_000) -> list[dict]:
    """Fetch one allowlisted public feed. No arbitrary URL input is accepted."""
    source = SOURCES.get(source_id)
    if source is None:
        raise ValueError("unknown source_id")
    if not 1 <= timeout <= 30:
        raise ValueError("timeout must be between 1 and 30 seconds")
    if not 1024 <= max_bytes <= 2_000_000:
        raise ValueError("max_bytes must be between 1 KB and 2 MB")
    request = Request(source.feed_url, headers={"User-Agent": "SmartFinancialNewsCell/0.1 (+public RSS reader)", "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml"})
    try:
        with urlopen(request, timeout=timeout) as response:
            if response.status != 200:
                raise RuntimeError(f"feed returned HTTP {response.status}")
            payload = response.read(max_bytes + 1)
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"feed fetch failed for {source_id}") from exc
    if len(payload) > max_bytes:
        raise ValueError("feed response exceeds configured size limit")
    return parse_feed_xml(source_id, payload)


def fetch_many(source_ids: Iterable[str]) -> dict[str, dict[str, object]]:
    """Fetch sources independently so one provider outage does not stop the batch.

    Each result has either events or a safe error string. Network exceptions are
    deliberately not copied verbatim because they may contain URLs or details.
    """
    results: dict[str, dict[str, object]] = {}
    for source_id in source_ids:
        try:
            results[source_id] = {"events": fetch_source(source_id), "error": None}
        except (RuntimeError, ValueError) as exc:
            results[source_id] = {"events": [], "error": str(exc)}
    return results
