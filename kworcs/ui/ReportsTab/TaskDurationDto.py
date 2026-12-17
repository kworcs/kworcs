from dataclasses import dataclass


@dataclass(frozen=True)
class TaskDurationDto:
    task_id : int
    task_name: str
    duration_ms: int