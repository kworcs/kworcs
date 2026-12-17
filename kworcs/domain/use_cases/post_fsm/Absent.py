from dataclasses import dataclass
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager


@dataclass(frozen=True)
class Absent:
    timebox_manager: TimeboxManager

    def execute(self, event=None):
        self.timebox_manager.pause_timebox()

