from dataclasses import dataclass
from typing import Iterable

from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.formatting.normalize_ids import normalize_ids
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class ToggleAbsenceDetectionOnTask:
    task_repo: TaskRepo
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher
    def execute(self, task_ids: int | Iterable[int]) -> None:
        task_ids = normalize_ids(task_ids)
        for task_id_str in task_ids:
            task_id = int(task_id_str)
            absence_detection_enabled = self.task_repo.get_absence_detection_enabled(task_id)
            not_absence_detection_enabled = not bool(absence_detection_enabled)
            self.task_repo.set_absence_detection_enabled(task_id, not_absence_detection_enabled)
        self.task_hierarchy_changed_publisher.publish()