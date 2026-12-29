"""Manual review command for pending Smart news events.

This command is never called by scheduled ingestion. A human reviewer must
supply a decision, rationale, and evidence links.
"""
from __future__ import annotations

import argparse
import json
import os

from .store import NewsStore


def main() -> int:
    parser = argparse.ArgumentParser(description="Record a manual editorial decision for one news event.")
    parser.add_argument("--database", default=os.environ.get("SMART_NEWS_DATABASE", "data/news.sqlite"))
    parser.add_argument("--event-id", required=True)
    parser.add_argument("--decision", required=True, choices=("verified", "rejected"))
    parser.add_argument("--reviewer", required=True)
    parser.add_argument("--reason", required=True)
    parser.add_argument("--evidence-urls", required=True, help="One HTTPS evidence URL per line.")
    args = parser.parse_args()
    evidence = [line.strip() for line in args.evidence_urls.splitlines() if line.strip()]
    store = NewsStore(args.database)
    try:
        event = store.review_event(
            args.event_id,
            decision=args.decision,
            reviewer=args.reviewer,
            reason=args.reason,
            evidence_urls=evidence,
        )
        history = store.review_history(args.event_id)
    finally:
        store.close()
    print(json.dumps({
        "event_id": event["event_id"],
        "verification_status": event["verification_status"],
        "confidence": event["confidence"],
        "review_count": len(history),
        "reviewed_at": history[-1]["reviewed_at"],
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
