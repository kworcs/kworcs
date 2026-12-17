from dataclasses import dataclass
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM


@dataclass(frozen=True)
class FsmDispatchResume:
    fsm: TaskManagerFSM
    def execute(self):
        self.fsm.present()