from dataclasses import dataclass


@dataclass(frozen=True)
class DomainContextDTO:
    id: int
    name: str
    #nodepath: str

    open_task_count: int
    closed_task_count: int
    task_count: int

    is_root: bool