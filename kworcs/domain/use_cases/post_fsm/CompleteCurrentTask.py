from dataclasses import dataclass

from kworcs.application.ApplicationServices.ArchiveTaskDocumentsApplicationService import \
    ArchiveTaskDocumentsApplicationService
from kworcs.application.ApplicationServices.TaskLifecycleDomainCoordinator import TaskLifecycleDomainCoordinator
from kworcs.application.Events.publishers.RecentTasksChangedPublisher import RecentTasksChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_cases.post_fsm.EndTimebox import EndTimebox
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo

"""
@CONTRACT UC-006 CompleteCurrentTask
@USER_STORY
    A task is running. The user presses the button "Complete current task" on the TasksControlPanel. The currently running task is marked as completed. 
@GUARANTEES
    G001 Active task is completed 
    G002 Selected task documents are archived  
@PRE_CONDITIONS
    PRE001 A task is running
@DELEGATES
    AS001 CompleteTaskApplicationService
    AS002 ArchiveTaskDocumentsApplicationService
@POST_CONDITIONS
    POST001 Absense detection service is disabled
"""
@dataclass(frozen=True)
class CompleteCurrentTask:
    timebox_manager : TimeboxManager
    task_selection_changed_publisher: TaskSelectionChangedPublisher

    app_state_repo: AppStateRepo
    vault_path_service: VaultPathService
    task_repo: TaskRepo
    end_timebox: EndTimebox
    task_lifecycle_domain_coordinator: TaskLifecycleDomainCoordinator
    archive_task_documents_application_service: ArchiveTaskDocumentsApplicationService
    obsidian_vault_filesystem_service: VaultFilesystemService
    domain_repo: DomainRepo
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher
    recent_tasks_changed_publisher: RecentTasksChangedPublisher

    def execute(self, task_id=None, event=None):
        if task_id is None: task_id = self.timebox_manager.get_active_task_id()
        if task_id is None: raise RuntimeError("No active task to end") # @implements(PC001)
        # self.task_lifecycle_application_coordinator.complete_current_task(active_task_id) # @implements(AS001, POST001)

        selected_domain = self.app_state_repo.get_selected_domain_id()
        orig_document_dir = self.vault_path_service.task_fspath(selected_domain, task_id)

        task_name = self.task_repo.get_task_name(task_id)
        if self.task_repo.has_open_descendants(task_id):
            open_descendant_ids = self.task_repo.get_open_descendants(task_id)
            open_descendant_names = [
                self.task_repo.get_task_name(open_descendant_id)
                for open_descendant_id in open_descendant_ids
            ]
            open_descendant_names_list = ", ".join(open_descendant_names)
            msg = f"Cannot complete task '{task_name}' with open descendents {open_descendant_names_list}"
            raise RuntimeError(msg)
        active_task_id = self.timebox_manager.get_active_task()
        if active_task_id == task_id:
            self.end_timebox.execute()

        # Domain
        self.task_lifecycle_domain_coordinator.complete_task(task_id)  # @implements(DC001, DC002, DC003)

        # self.app_state_repo.set_selected_task_id(previously_selected_task_id) # @end_implements(AC002)
        # self.absence_detection_lifecycle_policy.on_complete_task()

        completed_document_dir = self.vault_path_service.task_fspath(
            selected_domain,
            task_id
        )
        self.archive_task_documents_application_service.execute(
            task_id,
            orig_document_dir,
            completed_document_dir
        )  # @implements(AS002)

        self.obsidian_vault_filesystem_service.remove_empty_directories()
        # Application
        domain_id = self.app_state_repo.get_selected_domain_id()

        previously_selected_task_id = self.domain_repo.get_previously_selected_task(domain_id)
        self.domain_repo.set_selected_task(domain_id, previously_selected_task_id)
        self.domain_repo.set_previously_selected_task(domain_id, None)

        # Events
        self.task_selection_changed_publisher.publish(previously_selected_task_id)  # @implements(AC001)
        self.task_hierarchy_changed_publisher.publish()  # @implements(AC003)
        self.recent_tasks_changed_publisher.publish()  # @implements(AC004)

        self.task_selection_changed_publisher.publish()

