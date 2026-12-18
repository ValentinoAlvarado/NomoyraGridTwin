from __future__ import annotations

import math
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone

from edge_runtime.profile import SignalProfile


def generate_samples(
    profile: SignalProfile, count: int, *, start_at: datetime | None = None
) -> Iterator[tuple[int, float, datetime]]:
    """Generate deterministic synthetic samples; this is not a physical sensor driver."""
    if count < 1:
        raise ValueError("count must be at least 1")
    start = start_at or datetime.now(timezone.utc)
    if start.tzinfo is None or start.utcoffset() is None:
        raise ValueError("start_at must be timezone-aware")
    for sequence in range(count):
        phase = 2.0 * math.pi * (sequence % profile.period_samples) / profile.period_samples
        value = profile.center + profile.amplitude * math.sin(phase)
        acquired_at = start.astimezone(timezone.utc) + timedelta(milliseconds=profile.expected_period_ms * sequence)
        yield sequence, round(value, 6), acquired_at
