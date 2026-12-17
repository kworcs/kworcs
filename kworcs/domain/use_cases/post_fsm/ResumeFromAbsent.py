from dataclasses import dataclass

from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class ResumeFromAbsent:
    timebox_manager: TimeboxManager
    task_repo: TaskRepo
    system_service_call_state_manager: SystemServiceCallStateManager

    def execute(self, event=None):
        task_id = self.timebox_manager.get_active_task()
        task_name = self.task_repo.get_task_name(task_id)

        if task_id is None or task_name is None: raise RuntimeError("No paused task to resume")
        if self.timebox_manager.time_entry_id is not None: raise RuntimeError("Cannot resume: timebox already running")

        self.timebox_manager.resume_timebox()

        self.system_service_call_state_manager.absence_detection_service_called = True

