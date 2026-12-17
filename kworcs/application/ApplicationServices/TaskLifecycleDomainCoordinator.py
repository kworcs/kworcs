from dataclasses import dataclass

from kworcs.domain.stateful_services.AbsenceDetectionService import AbsenceDetectionService
from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.domain.stateless_services.temporal_normalisation.UpdateTemporalModelService import UpdateTemporalModelService


@dataclass(frozen=True)
class TaskLifecycleDomainCoordinator:
    task_repo: TaskRepo
    timebox_manager: TimeboxManager
    temporal_model_service: UpdateTemporalModelService
    absence_detection_service: AbsenceDetectionService
    misc_state_manager : SystemServiceCallStateManager

    def complete_task(self, task_id : int):
        self.end_timebox(task_id, no_temporal=True)
        self.task_repo.end_task(task_id)
        self.temporal_model_service.execute()

    def start_selected_task(self, task_id : int):
        pass

    def end_timebox(self, task_id : int, no_temporal=False):
        self.timebox_manager.end_timebox()
        self.timebox_manager.set_active_task_id(None)
        self.misc_state_manager.absence_detection_service_ended = True
        if not no_temporal:
            self.temporal_model_service.execute()

    def absent(self, task_id : int):
        pass
    def resume(self, task_id : int):
        pass