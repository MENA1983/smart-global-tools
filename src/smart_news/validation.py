"""Dependency-free validation for Smart News Event v1."""
from __future__ import annotations

from datetime import datetime
import math
from urllib.parse import urlsplit

SCHEMA_VERSION = "1.0"
ALLOWED_MARKETS = {
    "forex", "equities", "crypto", "gold", "commodities",
    "macro", "bonds", "energy", "other",
}
ALLOWED_VERIFICATION = {"pending", "verified", "rejected"}


def _is_http_url(value: object) -> bool:
    if not isinstance(value, str) or not value or any(ord(ch) < 32 for ch in value):
        return False
    try:
        parsed = urlsplit(value)
        # Accessing .port also rejects malformed ports, while valid custom ports remain allowed.
        _ = parsed.port
        return (
            parsed.scheme.lower() in {"http", "https"}
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


def _is_aware_iso_datetime(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, TypeError, OverflowError):
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None




def _valid_confidence(value: int | float) -> bool:
    try:
        return math.isfinite(value) and 0 <= value <= 1
    except (OverflowError, TypeError, ValueError):
        return False


def validate_event(event: object) -> list[str]:
    """Return validation errors; malformed JSON-like values never raise."""
    if not isinstance(event, dict):
        return ["event must be a JSON object"]

    errors: list[str] = []
    required = {
        "schema_version", "event_id", "source", "title", "summary",
        "canonical_url", "published_at", "ingested_at", "language",
        "markets", "verification_status", "confidence",
    }
    missing = sorted(required - set(event))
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
        name = source.get("name")
        if not isinstance(name, str) or not name.strip() or len(name) > 160:
            errors.append("source.name must be a non-empty string up to 160 characters")
        if not _is_http_url(source.get("url")):
            errors.append("source.url must be a safe HTTP(S) URL")
        if set(source) - {"name", "url"}:
            errors.append("source contains unknown fields")

    if not _is_http_url(event.get("canonical_url")):
        errors.append("canonical_url must be a safe HTTP(S) URL")

    for field in ("published_at", "ingested_at"):
        if not _is_aware_iso_datetime(event.get(field)):
            errors.append(f"{field} must be a timezone-aware ISO-8601 datetime")
    if "source_updated_at" in event and not _is_aware_iso_datetime(event["source_updated_at"]):
        errors.append("source_updated_at must be a timezone-aware ISO-8601 datetime")

    markets = event.get("markets")
    if not isinstance(markets, list) or not markets:
        errors.append("markets must be a non-empty list")
    else:
        if any(not isinstance(market, str) or market not in ALLOWED_MARKETS for market in markets):
            errors.append("markets contains an unsupported market label")
        elif len(set(markets)) != len(markets):
            errors.append("markets must not contain duplicates")

    status = event.get("verification_status")
    if not isinstance(status, str) or status not in ALLOWED_VERIFICATION:
        errors.append("verification_status is invalid")

    confidence = event.get("confidence")
    if confidence is not None and (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not _valid_confidence(confidence)
    ):
        errors.append("confidence must be null (unassessed) or a finite number between 0 and 1")

    for optional_list in ("instruments", "tags"):
        value = event.get(optional_list, [])
        if not isinstance(value, list) or any(
            not isinstance(item, str) or not item.strip() for item in value
        ):
            errors.append(f"{optional_list} must be a list of non-empty strings")

    unknown = set(event) - required - {"instruments", "tags", "source_updated_at"}
    if unknown:
        errors.append("unknown fields: " + ", ".join(sorted(map(str, unknown))))

    return errors
