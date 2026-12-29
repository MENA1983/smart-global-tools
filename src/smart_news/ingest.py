"""Run the allowlisted RSS/Atom intake into a local SQLite archive.

The runner is intended for scheduled GitHub Actions use. It does not publish,
verify, or export news; all ingested events remain pending.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path

from .feeds import SOURCES, fetch_many
from .store import NewsStore
from .validation import validate_event


def run_ingestion(database: str | Path, source_ids: list[str] | None = None) -> dict:
    selected = source_ids if source_ids is not None else sorted(SOURCES)
    selected = list(dict.fromkeys(selected))
    results = fetch_many(selected)
    events = [event for item in results.values() for event in item["events"]]
    validation_results = [validate_event(event) for event in events]
    validation_errors = [error for errors in validation_results for error in errors]
    invalid_events = sum(bool(errors) for errors in validation_results)
    invalid_reasons = dict(Counter(error.split(" ", 1)[0] for error in validation_errors))
    store = NewsStore(database)
    try:
        persistence = store.save_events(events)
    finally:
        store.close()
    return {
        "sources_requested": len(selected),
        "sources_succeeded": sum(item["error"] is None for item in results.values()),
        "sources_failed": {key: item["error"] for key, item in results.items() if item["error"] is not None},
        "events_fetched": len(events),
        "events_inserted": persistence["inserted"],
        "events_revised": persistence["revised"],
        "events_skipped": persistence["skipped"],
        "events_invalid": invalid_events,
        "events_invalid_reasons": invalid_reasons,
        "events_duplicate": persistence["skipped"] - invalid_events,
        "verification_policy": "all_ingested_events_remain_pending",
        "database_path": str(database),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch approved financial news feeds into SQLite.")
    parser.add_argument("--database", default=os.environ.get("SMART_NEWS_DATABASE", "data/news.sqlite"))
    parser.add_argument("--source", action="append", choices=sorted(SOURCES))
    args = parser.parse_args()
    database = Path(args.database)
    database.parent.mkdir(parents=True, exist_ok=True)
    report = run_ingestion(database, args.source)
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 1 if report["sources_succeeded"] == 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
