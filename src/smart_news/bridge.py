"""Read-only export helpers for the Smart -> Mina-Trading-Lab bridge."""

from __future__ import annotations

from copy import deepcopy
from .validation import validate_event


def export_verified_events(events: list[dict]) -> list[dict]:
    """Return copies of valid, verified news events only.

    This function intentionally has no trading, broker, or write-back behavior.
    Invalid, pending, and rejected records are excluded.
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
        exported.append(deepcopy(event))
    return exported
