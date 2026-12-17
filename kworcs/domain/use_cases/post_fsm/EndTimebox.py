from dataclasses import dataclass
from kworcs.application.ApplicationServices.TaskLifecycleDomainCoordinator import TaskLifecycleDomainCoordinator
from kworcs.application.Events.publishers.RecentTasksChangedPublisher import RecentTasksChangedPublisher
from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateless_services.Obsidian.ObsidianDocumentCleanupService import ObsidianDocumentCleanupService
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class EndTimebox:
    task_selection_changed_publisher: TaskSelectionChangedPublisher
    task_lifecycle_domain_coordinator: TaskLifecycleDomainCoordinator
    timebox_manager: TimeboxManager
    obsidian_document_cleanup_service: ObsidianDocumentCleanupService
    app_state_repo: AppStateRepo
    task_selection_manager: SelectionManager
    recent_tasks_changed_publisher: RecentTasksChangedPublisher

    def execute(self, event=None):
        #self.task_lifecycle_application_coordinator.end_timebox()

        active_task_id = self.timebox_manager.get_active_task()
        if active_task_id is None: raise ValueError(
            "no active_task_id in EndTimebox")
        timebox_id = self.timebox_manager.get_timebox_id()
        if timebox_id is None: raise ValueError("no timebox_id in EndTimebox")

        # Domain
        self.task_lifecycle_domain_coordinator.end_timebox(active_task_id)

        # Application
        # self.absence_detection_lifecycle_policy.on_end_task_timebox()
        self.obsidian_document_cleanup_service.execute(active_task_id, timebox_id)
        domain_id = self.app_state_repo.get_selected_domain_id()
        self.app_state_repo.set_selected_task_id(self.task_selection_manager.get_selected_task(domain_id))

        # Events
        self.recent_tasks_changed_publisher.publish()

        self.task_selection_changed_publisher.publish()


