from dataclasses import dataclass

from kworcs.domain.event_publishers.ShowCompletedTasksPublisher import ShowCompletedTasksPublisher
from kworcs.domain.events.DomainExplorerVisibleChanged import DomainExplorerVisibleChanged
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo

@dataclass(frozen=True)
class ToggleShowCompletedTasks:
    app_state_repo: AppStateRepo
    show_completed_tasks_publisher: ShowCompletedTasksPublisher

    def execute(self):
        show = self.app_state_repo.get_flag(key="show_completed_tasks")
        show = not show
        self.app_state_repo.set_flag(key="show_completed_tasks", value=show)
        self.show_completed_tasks_publisher.publish(
            DomainExplorerVisibleChanged(show)
        )