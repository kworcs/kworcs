from dataclasses import dataclass


@dataclass(frozen=True)
class TimeboxResumed:
    timebox_id: int