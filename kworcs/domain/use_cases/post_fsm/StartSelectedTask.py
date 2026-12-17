from dataclasses import dataclass

from kworcs.application.Events.publishers.RecentTasksChangedPublisher import RecentTasksChangedPublisher
from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.domain.event_publishers.TimeboxStartedPublisher import TimeboxStartedPublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateless_services.CreateIdFileService import CreateIdFileService
from kworcs.domain.stateless_services.DocumentManagement.TaskTripleDocumentCreationAndAppendService import \
    TaskTripleDocumentCreationAndAppendService
from kworcs.domain.stateless_services.Obsidian.ObsidianDocumentStateCaptureService import \
    ObsidianDocumentStateCaptureService
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskDocumentLaunchService import ObsidianTaskDocumentLaunchService
from kworcs.domain.use_cases.domain.TimezoneMgr import TimezoneMgr
from kworcs.domain.use_cases.post_fsm.EndTimebox import EndTimebox
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class StartSelectedTask:
    app_state_repo: AppStateRepo
    projection_repo: DomainRepo
    timebox_manager: TimeboxManager
    task_selection_manager: SelectionManager
    task_repo: TaskRepo
    timezone_mgr: TimezoneMgr
    obsidian_document_state_capture_service: ObsidianDocumentStateCaptureService

    task_triple_document_creation_and_append_service: TaskTripleDocumentCreationAndAppendService
    create_id_file_service: CreateIdFileService

    task_document_creation_and_launch_service: ObsidianTaskDocumentLaunchService
    misc_state_manager: SystemServiceCallStateManager
    task_selection_changed_publisher: TaskSelectionChangedPublisher
    recent_tasks_changed_publisher: RecentTasksChangedPublisher
    timebox_started_publisher: TimeboxStartedPublisher
    end_timebox : EndTimebox

    def execute(self):
        domain_id = self.app_state_repo.get_selected_domain_id()
        projection_name = self.projection_repo.get_scalar_where_id("name", domain_id)
        active_task_id = self.timebox_manager.get_active_task_id()
        if active_task_id:
            self.end_timebox.execute()
        selected_task_id = self.task_selection_manager.get_selected_task(domain_id)
        if selected_task_id is None: raise RuntimeError("No selected task to start")
        selected_task_name = self.task_repo.get_scalar_where_id("name", selected_task_id)
        self.timebox_manager.start_timebox(
            selected_task_id, self.timezone_mgr.get_configured_timezone_id()
        )

        ############################################################################################################
        # if not self.app_config.no_obsidian_document_load: # this should be in here
        # # this should be a use case or service of its own
        # timebox_id = self.timebox_manager.get_timebox_id()
        # # json file is not yet written
        # timebox_document_capture_state = self.obsidian_document_state_capture_service.phase1_backup(
        #     domain_id, selected_task_id, timebox_id
        # )
        #
        # self.task_triple_document_creation_and_append_service.execute(domain_id, selected_task_id)
        #
        # # json file gets written
        # self.obsidian_document_state_capture_service.phase2_hash_title_inserted_version_and_write_json_state_document(
        #     domain_id, selected_task_id, timebox_id, timebox_document_capture_state
        # )
        # self.create_id_file_service.ensure_exists(domain_id, selected_task_id)
        # self.task_document_creation_and_launch_service.execute(domain_id, selected_task_id)
        ############################################################################################################

        self.misc_state_manager.obsidian_service_called = True
        self.recent_tasks_changed_publisher.publish()
        self.timebox_started_publisher.publish()
        self.task_selection_changed_publisher.publish()