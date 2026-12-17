from dataclasses import dataclass


@dataclass(frozen=True)
class TimeboxEnded:
    timebox_id: int