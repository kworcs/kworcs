from dataclasses import dataclass


@dataclass(frozen=True)
class PresenceDetected:
    pass # occurred_at_ms: int