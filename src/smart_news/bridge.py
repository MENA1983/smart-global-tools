"""Read-only export helpers for the Smart -> Mina-Trading-Lab bridge."""

from __future__ import annotations

from copy import deepcopy
from urllib.parse import urlsplit

from .validation import validate_event


def _bridge_https_url(value: object) -> bool:
    """Require a credential-free HTTPS URL at the cross-repository boundary."""
    if not isinstance(value, str) or not value or any(ord(ch) < 32 for ch in value):
        return False
    try:
        parsed = urlsplit(value)
        _ = parsed.port
        return (
            parsed.scheme.lower() == "https"
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


def export_verified_events(events: list[dict]) -> list[dict]:
    """Return copies of valid, verified, HTTPS-only news events.

    This function intentionally has no trading, broker, or write-back behavior.
    Invalid, pending, rejected, and non-HTTPS records are excluded.
    """
    if not isinstance(events, list):
        raise TypeError("events must be a list")

    exported = []
    for event in events:
        if not isinstance(event, dict):
            continue
        if event.get("verification_status") != "verified":
            continue
        if validate_event(event):
            continue
        source = event.get("source")
        if not isinstance(source, dict):
            continue
        if not _bridge_https_url(source.get("url")):
            continue
        if not _bridge_https_url(event.get("canonical_url")):
            continue
        exported.append(deepcopy(event))
    return exported
