from dataclasses import dataclass

from kworcs.domain.use_cases.post_fsm.EndTimebox import EndTimebox
from kworcs.domain.use_cases.post_fsm.StartSelectedTask import StartSelectedTask


@dataclass(frozen=True)
class EndCurrentTimeboxAndStartSelectedTimebox:
    end_timebox : EndTimebox
    start_selected_timebox : StartSelectedTask

    def execute(self, event=None):
        self.end_timebox.execute()
        self.start_selected_timebox.execute()
