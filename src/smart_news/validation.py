"""Dependency-free validation for Smart News Event v1."""

from __future__ import annotations

from datetime import datetime
from urllib.parse import urlparse

SCHEMA_VERSION = "1.0"
ALLOWED_MARKETS = {
    "forex", "equities", "crypto", "gold", "commodities",
    "macro", "bonds", "energy", "other",
}
ALLOWED_VERIFICATION = {"pending", "verified", "rejected"}


def _is_http_url(value: object) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _is_aware_iso_datetime(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


def validate_event(event: object) -> list[str]:
    """Return validation errors; an empty list means the event is valid."""
    errors: list[str] = []
    if not isinstance(event, dict):
        return ["event must be a JSON object"]

    required = {
        "schema_version", "event_id", "source", "title", "summary",
        "canonical_url", "published_at", "ingested_at", "language",
        "markets", "verification_status", "confidence",
    }
    missing = sorted(required - event.keys())
    if missing:
        errors.append("missing required fields: " + ", ".join(missing))

    if event.get("schema_version") != SCHEMA_VERSION:
        errors.append("unsupported schema_version")

    for field, limit in (("event_id", 160), ("title", 500), ("summary", 5000), ("language", 35)):
        value = event.get(field)
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            errors.append(f"{field} must be a non-empty string up to {limit} characters")

    source = event.get("source")
    if not isinstance(source, dict):
        errors.append("source must be an object")
    else:
        if not isinstance(source.get("name"), str) or not source["name"].strip():
            errors.append("source.name must be a non-empty string")
        if not _is_http_url(source.get("url")):
            errors.append("source.url must be an HTTP(S) URL")

    if not _is_http_url(event.get("canonical_url")):
        errors.append("canonical_url must be an HTTP(S) URL")

    for field in ("published_at", "ingested_at"):
        if not _is_aware_iso_datetime(event.get(field)):
            errors.append(f"{field} must be a timezone-aware ISO-8601 datetime")

    markets = event.get("markets")
    if not isinstance(markets, list) or not markets:
        errors.append("markets must be a non-empty list")
    elif any(market not in ALLOWED_MARKETS for market in markets):
        errors.append("markets contains an unsupported market label")

    status = event.get("verification_status")
    if status not in ALLOWED_VERIFICATION:
        errors.append("verification_status is invalid")

    confidence = event.get("confidence")
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
        errors.append("confidence must be a number between 0 and 1")

    for optional_list in ("instruments", "tags"):
        value = event.get(optional_list, [])
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            errors.append(f"{optional_list} must be a list of non-empty strings")

    allowed = required | {"instruments", "tags"}
    unknown = sorted(set(event) - allowed)
    if unknown:
        errors.append("unknown fields: " + ", ".join(unknown))

    return errors
