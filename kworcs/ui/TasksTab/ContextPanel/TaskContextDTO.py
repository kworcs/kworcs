from dataclasses import dataclass


@dataclass(frozen=True)
class TaskContextDTO:
    id: int
    parent_id: int
    domain_id : int
    name: str
    #nodepath: str
    #status: str

    total_time_ms: int
    #current_timebox_time_ms: int

    timebox_count: int
    time_entry_count: int

    is_running: bool
    is_completed: bool
    absence_detection_enabled: bool