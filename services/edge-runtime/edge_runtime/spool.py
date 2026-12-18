from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


@dataclass(frozen=True)
class SpoolRecord:
    event_id: str
    topic: str
    payload: str
    attempts: int


class SqliteOutbox:
    """Durable local outbox. QoS 1 delivery is at-least-once, not exactly-once."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path, timeout=10) as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS edge_outbox (
                    event_id TEXT PRIMARY KEY, topic TEXT NOT NULL, payload TEXT NOT NULL,
                    created_at TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
                    next_attempt_at TEXT, last_error TEXT, published_at TEXT
                )
            """)
            connection.execute(
                "CREATE INDEX IF NOT EXISTS ix_edge_outbox_pending "
                "ON edge_outbox(published_at, next_attempt_at, created_at)"
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA synchronous=FULL")
        return connection

    def enqueue(self, topic: str, event: dict) -> bool:
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id:
            raise ValueError("Outbox event must contain event_id")
        if not topic or topic.startswith("/") or "#" in topic or "+" in topic:
            raise ValueError("Invalid MQTT publish topic")
        payload = json.dumps(event, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT OR IGNORE INTO edge_outbox (event_id, topic, payload, created_at) VALUES (?, ?, ?, ?)",
                (event_id, topic, payload, now),
            )
            return cursor.rowcount == 1

    def pending(self, limit: int = 100) -> list[SpoolRecord]:
        if limit < 1:
            raise ValueError("limit must be at least 1")
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT event_id, topic, payload, attempts FROM edge_outbox
                   WHERE published_at IS NULL AND (next_attempt_at IS NULL OR next_attempt_at <= ?)
                   ORDER BY created_at, event_id LIMIT ?""", (now, limit)
            ).fetchall()
        return [SpoolRecord(row["event_id"], row["topic"], row["payload"], row["attempts"]) for row in rows]

    def mark_published(self, event_id: str) -> None:
        with self._connect() as connection:
            cursor = connection.execute(
                """UPDATE edge_outbox SET published_at = ?, last_error = NULL, next_attempt_at = NULL
                   WHERE event_id = ? AND published_at IS NULL""",
                (datetime.now(timezone.utc).isoformat(), event_id),
            )
            if cursor.rowcount != 1:
                raise KeyError(f"Pending event not found: {event_id}")

    def mark_failed(self, event_id: str, error: Exception) -> None:
        now = datetime.now(timezone.utc)
        with self._connect() as connection:
            row = connection.execute(
                "SELECT attempts FROM edge_outbox WHERE event_id = ? AND published_at IS NULL", (event_id,)
            ).fetchone()
            if row is None:
                raise KeyError(f"Pending event not found: {event_id}")
            attempts = int(row["attempts"]) + 1
            retry_seconds = min(2 ** min(attempts, 8), 300)
            connection.execute(
                """UPDATE edge_outbox SET attempts = ?, next_attempt_at = ?, last_error = ?
                   WHERE event_id = ? AND published_at IS NULL""",
                (attempts, (now + timedelta(seconds=retry_seconds)).isoformat(), str(error)[:500], event_id),
            )

    def stats(self) -> dict[str, int]:
        with self._connect() as connection:
            row = connection.execute("""SELECT COUNT(*) AS total,
                SUM(CASE WHEN published_at IS NULL THEN 1 ELSE 0 END) AS pending,
                SUM(CASE WHEN published_at IS NOT NULL THEN 1 ELSE 0 END) AS published
                FROM edge_outbox""").fetchone()
        return {"total": int(row["total"] or 0), "pending": int(row["pending"] or 0),
                "published": int(row["published"] or 0)}
