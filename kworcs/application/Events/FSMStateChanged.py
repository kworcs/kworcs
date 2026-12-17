from dataclasses import dataclass

@dataclass(frozen=True)
class FSMStateChanged:
    from_state : str
    to_state : str
    task_id : int
    task_name : str
    projection_task_path: str