from dataclasses import dataclass
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM


@dataclass(frozen=True)
class FsmDispatchStartSelectedTask:
    fsm: TaskManagerFSM
    def execute(self):
        self.fsm.start_selected_timebox()
