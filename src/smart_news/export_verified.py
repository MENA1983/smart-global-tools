"""Export only valid, manually verified news events to a JSON file."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .bridge import export_verified_events
from .store import NewsStore


def main() -> int:
    parser = argparse.ArgumentParser(description="Export verified Smart news events only.")
    parser.add_argument("--database", default=os.environ.get("SMART_NEWS_DATABASE", "data/news.sqlite"))
    parser.add_argument("--output", default="data/verified-events.json")
    parser.add_argument("--limit", type=int, default=1000)
    args = parser.parse_args()
    store = NewsStore(args.database)
    try:
        events = export_verified_events(store.list_events(status="verified", limit=args.limit))
    finally:
        store.close()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"exported_events": len(events), "output": str(output)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
