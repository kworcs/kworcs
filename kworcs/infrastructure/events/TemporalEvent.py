from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class TemporalEvent:
    """
    Represents an event that is periodically published by the TemporalEventScheduler.
    """

    event: Any
    interval_ms: int
    next_run_ms: int
    enabled: bool = True

    def schedule_next(self) -> None:
        self.next_run_ms += self.interval_ms