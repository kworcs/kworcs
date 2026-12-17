from dataclasses import dataclass


@dataclass(frozen=True)
class TimeboxPaused:
    timebox_id: int