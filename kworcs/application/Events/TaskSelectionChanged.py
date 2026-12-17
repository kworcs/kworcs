from dataclasses import dataclass

@dataclass(frozen=True)
class TaskSelectionChanged:
    task_id : int
    domain_id : int
