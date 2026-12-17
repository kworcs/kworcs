from dataclasses import dataclass
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM


@dataclass(frozen=True)
class FsmDispatchCompleteCurrentTimeboxAndStartSelected:
    fsm: TaskManagerFSM
    def execute(self):
        self.fsm.end_current_timebox_and_start_selected()
