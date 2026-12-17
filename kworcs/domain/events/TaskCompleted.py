from dataclasses import dataclass


@dataclass(frozen=True)
class TaskCompleted:
    timebox_id: int