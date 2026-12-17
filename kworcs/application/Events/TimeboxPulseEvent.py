from dataclasses import dataclass


@dataclass(frozen=True)
class TimeboxPulseEvent:
    timebox_id: int
    timestamp_ms: int