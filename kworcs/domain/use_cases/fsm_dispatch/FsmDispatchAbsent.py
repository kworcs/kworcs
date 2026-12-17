from dataclasses import dataclass
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM


@dataclass(frozen=True)
class FsmDispatchAbsent:
    fsm: TaskManagerFSM
    def execute(self):
        self.fsm.absent()