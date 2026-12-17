from dataclasses import dataclass


@dataclass(frozen=True)
class TimeboxStarted:
    timebox_id: int