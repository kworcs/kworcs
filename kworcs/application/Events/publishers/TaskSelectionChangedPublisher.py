from dataclasses import dataclass

from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.application.Events.TaskSelectionChanged import TaskSelectionChanged


@dataclass(frozen=True)
class TaskSelectionChangedPublisher:
    event_bus: EventBus
    app_query : AppQuery
    def publish(self, task_id=None, projection_id=None):

        if task_id is None:
            if projection_id is None:
                projection_id = self.app_query.get_selected_domain_id()
            task_id = self.app_query.get_selected_task(
                projection_id
            )
        else:
            if projection_id is None:
                projection_id = self.app_query.get_task_domain_id(task_id)
        self.event_bus.publish(
            TaskSelectionChanged(task_id, projection_id)
        )