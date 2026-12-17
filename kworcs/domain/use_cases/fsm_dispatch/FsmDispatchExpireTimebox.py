from dataclasses import dataclass
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM


@dataclass(frozen=True)
class FsmDispatchExpireTimebox:
    fsm: TaskManagerFSM
    def execute(self):
        self.fsm.expire_timebox()