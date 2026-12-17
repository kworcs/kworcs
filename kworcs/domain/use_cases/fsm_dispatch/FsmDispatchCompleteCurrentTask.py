from dataclasses import dataclass
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM


@dataclass(frozen=True)
class FsmDispatchCompleteCurrentTask:
    fsm: TaskManagerFSM
    def execute(self):
        self.fsm.complete_current_task()