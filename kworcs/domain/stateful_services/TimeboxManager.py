import logging
from dataclasses import dataclass

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo


@dataclass
class TimeboxManager:
    time_entry_repo: TimeEntryRepo
    timebox_repo: TimeboxRepo
    clock: Clock

    def __post_init__(self):
        self.timebox_id = None
        self.time_entry_id = None
        self.active_task_id = None
        self.logger = logging.getLogger(__name__)

    def start_timebox(self, active_task_id: int, timezone_id : int):
        self.timebox_id = self.timebox_repo.create_timebox(active_task_id, timezone_id)
        (time_entry_id, created_at_ms) = self.time_entry_repo.start(active_task_id, self.timebox_id)
        self.time_entry_id = time_entry_id
        self.active_task_id = active_task_id

    def pause_timebox(self) -> None:
        self.time_entry_repo.stop(self.time_entry_id)
        self.time_entry_id = None

    def resume_timebox(self):
        active_task_id = self.active_task_id
        timebox_id = self.timebox_id
        (time_entry_id, created_at_ms) = self.time_entry_repo.start(active_task_id, timebox_id)
        self.time_entry_id = time_entry_id

    def end_timebox(self) -> None:
        if self.time_entry_id:
            self.time_entry_repo.stop(self.time_entry_id)
            self.time_entry_id = None
        if self.timebox_id:
            self.timebox_repo.end_timebox(self.timebox_id)
            self.timebox_id = None
        self.active_task_id = None

    def set_active_task_id(self, active_task_id):
        self.active_task_id = active_task_id

    def get_active_task_id(self):
        return self.active_task_id

    def get_active_task(self):
        return self.get_active_task_id()

    def get_time_entry_id(self):
        return self.time_entry_id

    def get_timebox_id(self):
        return self.timebox_id

    def get_current_timebox_length_seconds(self):
        if self.timebox_id is None:
            return 0

        entries = self.time_entry_repo.get_by_timebox_id(self.timebox_id)
        now_ms = ZonedTime(self.clock.now()).epoch_ms

        total_seconds = 0

        for entry in entries:
            if entry.ended_at_ms is not None:
                total_seconds += (entry.ended_at_ms - entry.started_at_ms) // 1000
            else:
                total_seconds += (now_ms - entry.started_at_ms) // 1000

        return total_seconds

    def get_current_timebox_length_minutes(self):
        return self.get_current_timebox_length_seconds() // 60

    def save(self, active_task_id, time_entry_id):
        if active_task_id is not None:
            self.active_task_id = active_task_id

        if time_entry_id is not None:
            self.time_entry_id = time_entry_id