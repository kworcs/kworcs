from dataclasses import dataclass

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo


@dataclass
class SetLastSeenPulse:
    timebox_manager : TimeboxManager
    timebox_repo : TimeboxRepo
    time_entry_repo: TimeEntryRepo
    def execute(self):
        now_ms = ZonedTime().epoch_ms
        timebox_id = self.timebox_manager.get_timebox_id()
        if timebox_id is not None:
            self.timebox_repo.set_last_pulse(timebox_id, now_ms)
            time_entry_id = self.timebox_manager.get_time_entry_id()
            if time_entry_id is not None:
                self.time_entry_repo.set_last_pulse(time_entry_id, now_ms)