"""SQLite persistence for normalized Smart news events."""
from __future__ import annotations

from contextlib import contextmanager
import json
import sqlite3
from pathlib import Path
from typing import Iterable, Iterator

from .validation import validate_event


class NewsStore:
    """Small local archive with stable in-memory and file-backed behavior."""

    def __init__(self, database: str | Path):
        self.database = str(database)
        self._memory_connection: sqlite3.Connection | None = None
        if self.database == ":memory:":
            self._memory_connection = sqlite3.connect(":memory:", timeout=5)
            self._memory_connection.row_factory = sqlite3.Row
        else:
            Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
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
            connection.execute("CREATE INDEX IF NOT EXISTS idx_news_published ON news_events(published_at DESC)")
            connection.execute("CREATE INDEX IF NOT EXISTS idx_news_status ON news_events(verification_status)")

    def _connect(self) -> sqlite3.Connection:
        if self._memory_connection is not None:
            return self._memory_connection
        connection = sqlite3.connect(self.database, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            with connection:
                yield connection
        finally:
            if connection is not self._memory_connection:
                connection.close()

    def close(self) -> None:
        """Close the persistent in-memory connection, if one is owned."""
        if self._memory_connection is not None:
            self._memory_connection.close()
            self._memory_connection = None

    def save_events(self, events: Iterable[dict]) -> dict[str, int]:
        """Insert valid events once; never overwrite an existing reviewed record."""
        inserted = skipped = 0
        with self._connection() as connection:
            for event in events:
                if validate_event(event):
                    skipped += 1
                    continue
                cursor = connection.execute(
                    """INSERT OR IGNORE INTO news_events
                    (event_id, source_name, canonical_url, published_at, ingested_at,
                     verification_status, payload_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        event["event_id"], event["source"]["name"], event["canonical_url"],
                        event["published_at"], event["ingested_at"],
                        event["verification_status"],
                        json.dumps(event, ensure_ascii=False, sort_keys=True, allow_nan=False),
                    ),
                )
                inserted += cursor.rowcount
                skipped += 1 - cursor.rowcount
        return {"inserted": inserted, "skipped": skipped}

    def get_event(self, event_id: str) -> dict | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT payload_json FROM news_events WHERE event_id = ?", (event_id,)
            ).fetchone()
        return json.loads(row["payload_json"]) if row else None

    def list_events(self, *, status: str | None = None, limit: int = 100) -> list[dict]:
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 1000:
            raise ValueError("limit must be an integer between 1 and 1000")
        if status is not None and (not isinstance(status, str) or status not in {"pending", "verified", "rejected"}):
            raise ValueError("invalid verification status")
        query = "SELECT payload_json FROM news_events"
        params: tuple = ()
        if status:
            query += " WHERE verification_status = ?"
            params = (status,)
        query += " ORDER BY published_at DESC LIMIT ?"
        params += (limit,)
        with self._connection() as connection:
            rows = connection.execute(query, params).fetchall()
        return [json.loads(row["payload_json"]) for row in rows]
