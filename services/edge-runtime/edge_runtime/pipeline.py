from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from edge_runtime.spool import SqliteOutbox


class Publisher(Protocol):
    def publish(self, topic: str, payload: str) -> None: ...


@dataclass(frozen=True)
class FlushReport:
    published: int
    failed: int
    remaining: int


def flush_outbox(spool: SqliteOutbox, publisher: Publisher, limit: int = 100) -> FlushReport:
    published = 0
    failed = 0
    for record in spool.pending(limit):
        try:
            publisher.publish(record.topic, record.payload)
        except Exception as exc:
            spool.mark_failed(record.event_id, exc)
            failed += 1
            break
        spool.mark_published(record.event_id)
        published += 1
    return FlushReport(published=published, failed=failed, remaining=spool.stats()["pending"])
