"""SQLite persistence for normalized Smart news events."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Iterable

from .validation import validate_event


class NewsStore:
    """Small local archive; deployment storage can be replaced behind this API."""

    def __init__(self, database: str | Path):
        self.database = str(database)
        if self.database != ":memory:":
            Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS news_events (
                    event_id TEXT PRIMARY KEY,
                    source_name TEXT NOT NULL,
                    canonical_url TEXT NOT NULL,
                    published_at TEXT NOT NULL,
                    ingested_at TEXT NOT NULL,
                    verification_status TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
            """)
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_news_published ON news_events(published_at DESC)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_news_status ON news_events(verification_status)"
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        return connection

    def save_events(self, events: Iterable[dict]) -> dict[str, int]:
        """Insert valid events once; never overwrite an existing reviewed record."""
        inserted = 0
        skipped = 0
        with self._connect() as connection:
            for event in events:
                errors = validate_event(event)
                if errors:
                    skipped += 1
                    continue
                cursor = connection.execute(
                    """INSERT OR IGNORE INTO news_events
                    (event_id, source_name, canonical_url, published_at, ingested_at,
                     verification_status, payload_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        event["event_id"],
                        event["source"]["name"],
                        event["canonical_url"],
                        event["published_at"],
                        event["ingested_at"],
                        event["verification_status"],
                        json.dumps(event, ensure_ascii=False, sort_keys=True),
                    ),
                )
                inserted += cursor.rowcount
                skipped += 1 - cursor.rowcount
        return {"inserted": inserted, "skipped": skipped}

    def get_event(self, event_id: str) -> dict | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT payload_json FROM news_events WHERE event_id = ?", (event_id,)
            ).fetchone()
        return json.loads(row["payload_json"]) if row else None

    def list_events(self, *, status: str | None = None, limit: int = 100) -> list[dict]:
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        if status not in {None, "pending", "verified", "rejected"}:
            raise ValueError("invalid verification status")
        query = "SELECT payload_json FROM news_events"
        params: tuple = ()
        if status:
            query += " WHERE verification_status = ?"
            params = (status,)
        query += " ORDER BY published_at DESC LIMIT ?"
        params += (limit,)
        with self._connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [json.loads(row["payload_json"]) for row in rows]
