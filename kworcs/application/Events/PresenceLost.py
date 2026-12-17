from dataclasses import dataclass


@dataclass(frozen=True)
class PresenceLost:
    pass # occurred_at_ms: int