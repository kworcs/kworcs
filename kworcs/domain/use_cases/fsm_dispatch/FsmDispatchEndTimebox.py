from dataclasses import dataclass
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM


@dataclass(frozen=True)
class FsmDispatchEndTimebox:
    fsm: TaskManagerFSM
    def execute(self):
        self.fsm.end_timebox()