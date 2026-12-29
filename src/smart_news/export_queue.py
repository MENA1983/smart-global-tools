"""Build a compact JSON queue of valid pending news events for human review."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .store import NewsStore
from .validation import validate_event


def build_review_queue(events: list[dict]) -> list[dict]:
    queue = []
    for event in events:
        if not isinstance(event, dict) or event.get("verification_status") != "pending":
            continue
        if validate_event(event):
            continue
        queue.append({
            "event_id": event["event_id"],
            "title": event["title"],
            "summary": event["summary"],
            "source_name": event["source"]["name"],
            "source_url": event["source"]["url"],
            "canonical_url": event["canonical_url"],
            "published_at": event["published_at"],
            "language": event["language"],
            "markets": event["markets"],
            "confidence": None,
            "review_state": "pending_human_review",
        })
    return queue


def main() -> int:
    parser = argparse.ArgumentParser(description="Export pending events for human editorial review.")
    parser.add_argument("--database", default=os.environ.get("SMART_NEWS_DATABASE", "data/news.sqlite"))
    parser.add_argument("--output", default="data/pending-review-queue.json")
    parser.add_argument("--limit", type=int, default=1000)
    args = parser.parse_args()
    store = NewsStore(args.database)
    try:
        queue = build_review_queue(store.list_events(status="pending", limit=args.limit))
    finally:
        store.close()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"pending_events": len(queue), "output": str(output)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
