"""SQLite persistence for normalized Smart news events."""
from __future__ import annotations

from contextlib import contextmanager
import ipaddress
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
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
            connection.execute("""
                CREATE TABLE IF NOT EXISTS news_event_revisions (
                    revision_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL REFERENCES news_events(event_id),
                    previous_payload_json TEXT NOT NULL,
                    incoming_payload_json TEXT NOT NULL,
                    previous_verification_status TEXT NOT NULL,
                    detected_at TEXT NOT NULL
                )
            """)
            connection.execute("CREATE INDEX IF NOT EXISTS idx_news_revisions_event ON news_event_revisions(event_id, revision_id DESC)")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS news_reviews (
                    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL REFERENCES news_events(event_id),
                    decision TEXT NOT NULL CHECK (decision IN ('verified', 'rejected')),
                    reviewer TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    evidence_json TEXT NOT NULL,
                    reviewed_at TEXT NOT NULL
                )
            """)
            connection.execute("CREATE INDEX IF NOT EXISTS idx_news_reviews_event ON news_reviews(event_id, review_id DESC)")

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
            connection.execute("PRAGMA foreign_keys = ON")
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
        """Insert new events and preserve changed source versions for human review."""
        inserted = revised = skipped = 0
        content_fields = (
            "source", "title", "summary", "canonical_url", "published_at",
            "language", "markets", "instruments",
        )
        with self._connection() as connection:
            for event in events:
                if validate_event(event):
                    skipped += 1
                    continue
                encoded = json.dumps(event, ensure_ascii=False, sort_keys=True, allow_nan=False)
                row = connection.execute(
                    "SELECT payload_json, verification_status FROM news_events WHERE event_id = ?",
                    (event["event_id"],),
                ).fetchone()
                if row is None:
                    connection.execute(
                        """INSERT INTO news_events
                        (event_id, source_name, canonical_url, published_at, ingested_at,
                         verification_status, payload_json)
                        VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (
                            event["event_id"], event["source"]["name"], event["canonical_url"],
                            event["published_at"], event["ingested_at"],
                            event["verification_status"], encoded,
                        ),
                    )
                    inserted += 1
                    continue

                previous = json.loads(row["payload_json"])
                if all(previous.get(field) == event.get(field) for field in content_fields):
                    # Timestamp-only metadata enrichment is not a content revision.
                    # Preserve editorial state while retaining the latest publisher update time.
                    refreshed = dict(previous)
                    refreshed["ingested_at"] = event["ingested_at"]
                    if event.get("source_updated_at") is not None:
                        refreshed["source_updated_at"] = event["source_updated_at"]
                    refreshed_json = json.dumps(
                        refreshed, ensure_ascii=False, sort_keys=True, allow_nan=False
                    )
                    connection.execute(
                        "UPDATE news_events SET ingested_at = ?, payload_json = ? WHERE event_id = ?",
                        (refreshed["ingested_at"], refreshed_json, event["event_id"]),
                    )
                    skipped += 1
                    continue

                # A changed source record invalidates the old editorial decision.
                # Keep both snapshots and return the current event to pending review.
                revised_event = dict(event)
                revised_event["verification_status"] = "pending"
                revised_event["confidence"] = None
                tags = revised_event.get("tags", [])
                if isinstance(tags, list):
                    revised_event["tags"] = sorted(set(
                        tag for tag in tags
                        if tag not in {"editorial_verified", "editorial_rejected"}
                    ) | {"source_revision_review_required"})
                revised_json = json.dumps(
                    revised_event, ensure_ascii=False, sort_keys=True, allow_nan=False
                )
                detected_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
                connection.execute(
                    """INSERT INTO news_event_revisions
                    (event_id, previous_payload_json, incoming_payload_json,
                     previous_verification_status, detected_at)
                    VALUES (?, ?, ?, ?, ?)""",
                    (event["event_id"], row["payload_json"], revised_json,
                     row["verification_status"], detected_at),
                )
                connection.execute(
                    """UPDATE news_events
                    SET source_name = ?, canonical_url = ?, published_at = ?, ingested_at = ?,
                        verification_status = 'pending', payload_json = ?
                    WHERE event_id = ?""",
                    (
                        revised_event["source"]["name"], revised_event["canonical_url"],
                        revised_event["published_at"], revised_event["ingested_at"],
                        revised_json, revised_event["event_id"],
                    ),
                )
                revised += 1
        return {"inserted": inserted, "revised": revised, "skipped": skipped}

    def get_event(self, event_id: str) -> dict | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT payload_json FROM news_events WHERE event_id = ?", (event_id,)
            ).fetchone()
        return json.loads(row["payload_json"]) if row else None

    @staticmethod
    def _registrable_domain(host: str) -> str:
        host = host.lower().rstrip(".")
        try:
            return ipaddress.ip_address(host).compressed
        except ValueError:
            pass
        labels = host.split(".")
        if len(labels) < 2:
            return host
        multi_label_suffixes = {
            "co.uk", "org.uk", "gov.uk", "ac.uk",
            "com.au", "net.au", "org.au", "edu.au", "gov.au",
            "co.nz", "org.nz", "govt.nz",
            "com.br", "com.cn", "com.sg", "com.hk", "co.jp", "co.in",
            "com.eg", "org.eg", "gov.eg", "com.sa", "com.ae", "com.tr",
            "com.mx", "com.ar", "co.za", "org.za", "gov.za",
            "com.my", "com.tw", "com.pk", "com.bd", "com.ng", "com.ph", "com.vn",
        }
        suffix = ".".join(labels[-2:])
        if suffix in multi_label_suffixes and len(labels) >= 3:
            return ".".join(labels[-3:])
        return ".".join(labels[-2:])

    @staticmethod
    def _review_evidence_is_https(url: object) -> bool:
        if not isinstance(url, str) or not url or any(ord(ch) < 32 for ch in url):
            return False
        try:
            parsed = urlsplit(url)
            _ = parsed.port
            return parsed.scheme.lower() == "https" and bool(parsed.hostname) and parsed.username is None and parsed.password is None
        except ValueError:
            return False

    def review_event(
        self,
        event_id: str,
        *,
        decision: str,
        reviewer: str,
        reason: str,
        evidence_urls: list[str],
    ) -> dict:
        """Record a manual editorial decision; verification requires two domains."""
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id must be a non-empty string")
        if not isinstance(decision, str) or decision not in {"verified", "rejected"}:
            raise ValueError("decision must be verified or rejected")
        if not isinstance(reviewer, str) or not reviewer.strip() or len(reviewer) > 120:
            raise ValueError("reviewer must be a non-empty string up to 120 characters")
        if not isinstance(reason, str) or not reason.strip() or len(reason) > 2000:
            raise ValueError("reason must be a non-empty string up to 2000 characters")
        if not isinstance(evidence_urls, list) or not evidence_urls:
            raise ValueError("at least one HTTPS evidence URL is required")
        if any(not self._review_evidence_is_https(url) for url in evidence_urls):
            raise ValueError("all evidence URLs must be valid HTTPS URLs")
        if len(set(evidence_urls)) != len(evidence_urls):
            raise ValueError("evidence URLs must not contain duplicates")
        domains = {
            self._registrable_domain(urlsplit(url).hostname or "")
            for url in evidence_urls
        }
        if decision == "verified":
            if len(domains) < 2:
                raise ValueError("verification requires evidence from at least two independent registrable domains")
        reviewed_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        with self._connection() as connection:
            row = connection.execute(
                "SELECT payload_json FROM news_events WHERE event_id = ?", (event_id,)
            ).fetchone()
            if row is None:
                raise KeyError("event_id not found")
            event = json.loads(row["payload_json"])
            if event.get("verification_status") != "pending":
                raise ValueError("only pending events can receive a first review decision")
            if decision == "verified" and event.get("canonical_url") not in evidence_urls:
                raise ValueError("verified evidence must include the original article URL")
            event["verification_status"] = decision
            tags = event.get("tags", [])
            if isinstance(tags, list):
                review_tag = "editorial_verified" if decision == "verified" else "editorial_rejected"
                event["tags"] = sorted(set(tags + [review_tag]))
            connection.execute(
                "UPDATE news_events SET verification_status = ?, payload_json = ? WHERE event_id = ?",
                (decision, json.dumps(event, ensure_ascii=False, sort_keys=True, allow_nan=False), event_id),
            )
            connection.execute(
                """INSERT INTO news_reviews
                (event_id, decision, reviewer, reason, evidence_json, reviewed_at)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (event_id, decision, reviewer.strip(), reason.strip(),
                 json.dumps(evidence_urls, ensure_ascii=False), reviewed_at),
            )
        return event

    def revision_history(self, event_id: str) -> list[dict]:
        """Return immutable before/after snapshots for source revisions."""
        with self._connection() as connection:
            rows = connection.execute(
                """SELECT revision_id, previous_payload_json, incoming_payload_json,
                          previous_verification_status, detected_at
                   FROM news_event_revisions WHERE event_id = ? ORDER BY revision_id""",
                (event_id,),
            ).fetchall()
        return [{
            "revision_id": row["revision_id"],
            "previous": json.loads(row["previous_payload_json"]),
            "incoming": json.loads(row["incoming_payload_json"]),
            "previous_verification_status": row["previous_verification_status"],
            "detected_at": row["detected_at"],
        } for row in rows]

    def review_history(self, event_id: str) -> list[dict]:
        with self._connection() as connection:
            rows = connection.execute(
                """SELECT decision, reviewer, reason, evidence_json, reviewed_at
                FROM news_reviews WHERE event_id = ? ORDER BY review_id""",
                (event_id,),
            ).fetchall()
        return [{
            "decision": row["decision"], "reviewer": row["reviewer"],
            "reason": row["reason"], "evidence_urls": json.loads(row["evidence_json"]),
            "reviewed_at": row["reviewed_at"],
        } for row in rows]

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
