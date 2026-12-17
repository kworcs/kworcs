from dataclasses import dataclass


@dataclass(frozen=True)
class TimePeriod:
    started_at_ms: int
    ended_at_ms: int

    @property
    def duration_ms(self) -> int:
        return self.ended_at_ms - self.started_at_ms