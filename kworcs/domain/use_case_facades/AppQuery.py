import os
from dataclasses import dataclass
from datetime import datetime
from importlib import resources
from pathlib import Path
from typing import List

from kworcs.domain.fsm.TaskManagerFSMDispatcher import TaskManagerFSMDispatcher
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentService import \
    KnowledgebaseDocumentService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.use_cases.domain.TimezoneMgr import TimezoneMgr
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DayBoundedSessionRepo import DayBoundedSessionRepo
from kworcs.infrastructure.database.repositories.DayBoundedAbsenceRepo import DayBoundedAbsenceRepo
from kworcs.infrastructure.database.repositories.DocumentRepo import DocumentDto
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo
from kworcs.infrastructure.database.repositories.ReadModelService import ReadModelService
from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator
from kworcs.infrastructure.database.repositories.SessionRepo import SessionRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo
from kworcs.infrastructure.database.repositories.DailyTaskStatsRepo import DailyTaskStatsRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeEntryRepo import DayBoundedTimeEntryRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeboxRepo import DayBoundedTimeboxRepo
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from kworcs.infrastructure.database.repositories.TimezoneRepo import TimezoneRepo
from kworcs.infrastructure.database.repositories.AbsenceRepo import AbsenceRepo
from kworcs.ui.TasksTab.ContextPanel.TaskContextDTO import TaskContextDTO
from kworcs.ui.DomainPanel.DomainContextDTO import DomainContextDTO
from kworcs.ui.KnowledgebaseTab.ContextPanel.FolderDTO import FolderDTO


@dataclass()#frozen=True)
class AppQuery:
    task_repo: TaskRepo
    knowledgebase_repo : KnowledgebaseFolderRepo
    repo_mediator: RepoMediator
    app_state_repo: AppStateRepo
    task_selection_manager: SelectionManager
    timebox_manager: TimeboxManager
    fsm_dispatcher: TaskManagerFSMDispatcher
    system_service_state_manager: SystemServiceCallStateManager
    timebox_repo: TimeboxRepo
    time_entry_repo: TimeEntryRepo
    read_model_service: ReadModelService
    period_repo: PeriodRepo
    day_bounded_time_entry_repo: DayBoundedTimeEntryRepo
    day_bounded_timebox_repo: DayBoundedTimeboxRepo
    daily_task_stats_repo: DailyTaskStatsRepo
    metrics_repo: MetricsRepo
    vault_path_service: VaultPathService
    app_config: AppConfig
    domain_repo : DomainRepo
    session_repo: SessionRepo
    absence_repo : AbsenceRepo
    day_bounded_session_repo : DayBoundedSessionRepo
    day_bounded_absence_repo: DayBoundedAbsenceRepo
    timezone_repo : TimezoneRepo
    timezone_mgr: TimezoneMgr
    knowledgebase_document_service: KnowledgebaseDocumentService

    def log_path(self, task_name: str):
        domain_id = self.app_state_repo.get_selected_domain_id()
        return self.vault_path_service.task_workbook_fspath(
            domain_id,
            self.get_task_id_from_task_name(task_name)
        )

    def get_selected_domain_id(self):
        return self.app_state_repo.get_selected_domain_id()

    def reference_path(self, projection_id: int, task_name: str):
        return self.vault_path_service.task_reference_fspath(
            projection_id,
            self.get_task_id_from_task_name(task_name)
        )

    def get_absence_detection_enabled_on_task(self, task_id : int):
        return self.task_repo.get_absence_detection_enabled(task_id)

    def get_unique_node_types(self):
        return self.task_repo.get_unique_node_types()

    def get_projected_task_hierarchy(self, domain_id: int | None = None, show_completed_tasks : bool = False):
        return self.read_model_service.get_projected_task_hierarchy(domain_id, show_completed_tasks)

    def get_projected_domain_hierarchy(self):
        return self.read_model_service.get_domain_hierarchy()

    def get_timebox_record_count(self):
        return self.timebox_repo.get_row_count()

    def get_active_timebox_record_id(self):
        return self.timebox_manager.get_timebox_id()

    def get_active_timebox_record_started_at(self):
        return self.timebox_repo.get_record_started_at(
            self.get_active_timebox_record_id()
        )

    def get_active_timebox_record_ended_at(self):
        return self.timebox_repo.get_record_ended_at(
            self.get_active_timebox_record_id()
        )

    def get_timebox_record_started_at(self, record_id):
        if record_id is None: raise RuntimeError("ID required")
        return self.timebox_repo.get_record_started_at(record_id)

    def get_timebox_record_ended_at(self, record_id):
        if record_id is None: raise RuntimeError("ID required")
        return self.timebox_repo.get_record_ended_at(record_id)

    def get_time_entry_record(self, time_entry_id):
        return self.time_entry_repo.get_by_id(time_entry_id)

    def get_timebox_record(self, timebox_id):
        return self.timebox_repo.get_by_id(timebox_id)

    def get_day_bounded_time_entry_record(self, time_entry_id):
        return self.day_bounded_time_entry_repo.get_by_id(time_entry_id)

    def get_day_bounded_timebox_record(self, timebox_id):
        return self.day_bounded_timebox_repo.get_by_id(timebox_id)

    def get_time_entry_record_count(self):
        return self.time_entry_repo.get_row_count()

    def get_active_time_entry_record_id(self):
        return self.timebox_manager.get_time_entry_id()

    def get_active_time_entry_record_started_at(self):
        id = self.get_active_time_entry_record_id()
        return self.time_entry_repo.get_started_at(id)

    def get_active_time_entry_record_ended_at(self):
        id = self.get_active_time_entry_record_id()
        return self.time_entry_repo.get_ended_at(id)

    def get_time_entry_record_ended_at(self, task_id : int):
        if task_id is None: raise RuntimeError("ID required")
        return self.time_entry_repo.get_ended_at(task_id)

    def get_time_entry_record_started_at(self, task_id : int):
        if task_id is None: raise RuntimeError("ID required")
        return self.time_entry_repo.get_started_at(task_id)

    def get_task_repo_connection(self):
        return self.task_repo.db_connection.connection

    def get_repo_mediator_connection(self):
        return self.repo_mediator.db_connection.connection

    # def get_tasks_split_sash(self):
    #     pos = self.app_state_repo.get_tasks_split_sash()
    #     return int(pos)

    def get_task_ancestor_path(self, task_id, **kwargs):
        return self.task_repo.get_node_path(task_id, **kwargs)

    def get_nodepath(self, task_id, **kwargs):
        return self.get_task_ancestor_path(task_id, **kwargs)

    def get_projection_nodepath(self, domain_id, **kwargs):
        return self.domain_repo.get_node_path(domain_id, **kwargs)

    def get_task_name(self, task_id):
        return self.task_repo.get_task_name(task_id)

    def get_task_id_from_task_name(self, task_name):
        if task_name is None: return None
        return self.task_repo.get_id_from_name(task_name)

    def get_knowledgebase_folder_id_from_name(self, knowledgebase_folder_name):
        if knowledgebase_folder_name is None: return None
        return self.knowledgebase_repo.get_id_from_name(knowledgebase_folder_name)

    def get_domain_id_from_name(self, domain_name):
        return self.domain_repo.get_id_from_name(domain_name)

    def get_domain_id_from_task_id(self, task_id):
        return self.task_repo.get_scalar_where_id("projection_id", task_id)

    def get_selected_knowledgebase_folder(self):
        return self.task_selection_manager.get_selected_knowledgebase_folder()

    def get_previously_selected_knowledgebase_folder_id(self):
        return self.task_selection_manager.get_previously_selected_knowledgebase_folder_id()

    def get_selected_domain(self):
        return self.app_state_repo.get_selected_domain_id()

    def get_selected_task(self, projection_id=None):
        if projection_id is None:
            projection_id = self.get_selected_domain()
        return self.domain_repo.get_selected_task(projection_id)

    def get_selected_task_name(self, projection_id=None):
        task_id = self.get_selected_task()
        task_name = self.task_repo.get_task_name(task_id)
        return task_name

    def get_previously_selected_task_name(self):
        domain_id = self.app_state_repo.get_selected_domain_id()
        previously_selected_task_id = self.domain_repo.get_previously_selected_task(domain_id)
        task_name = self.task_repo.get_task_name(previously_selected_task_id)
        return task_name

    def get_active_task(self):
        return self.timebox_manager.get_active_task()

    def get_fsm_state(self):
        return self.fsm_dispatcher.fsm.state

    def get_recently_used_items(self, number_of_items):
        return self.timebox_repo.get_recent_items(number_of_items)

    def get_active_task_id(self):
        return self.timebox_manager.get_active_task_id()

    def get_persisted_selected_task_id(self):
        domain_id = self.app_state_repo.get_selected_domain_id()
        return self.domain_repo.get_selected_task(domain_id)

    def get_active_task_name(self):
        task_id = self.timebox_manager.get_active_task_id()
        return self.get_task_name(task_id)

    def get_persisted_obsidian_service_active(self):
        return self.app_state_repo.get_obsidian_service_active()

    def get_persisted_admin_mode(self):
        return self.app_state_repo.get_admin_mode()

    def get_persisted_domain_explorer_visible_state(self):
        return self.app_state_repo.get_domain_explorer_visible_state()

    def get_persisted_system_notification_service_active(self):
        return self.app_state_repo.get_system_notification_service_active()

    def get_persisted_absence_detection_service_active(self):
        return self.app_state_repo.get_absence_detection_service_active()

    def get_persisted_window_dimensions_and_position(self):
        return self.app_state_repo.get_window_dimensions_and_position()

    def get_persisted_selected_domain_id(self):
        return self.app_state_repo.get_selected_domain_id()

    def get_obsidian_service_called(self):
        return self.system_service_state_manager.obsidian_service_called

    def get_system_notification_service_called(self):
        return self.system_service_state_manager.system_notification_service_called

    def get_absence_detection_started(self):
        return self.system_service_state_manager.absence_detection_service_called

    def get_absence_detection_ended(self):
        return self.system_service_state_manager.absence_detection_service_ended

    def get_task_count(self):
        return self.task_repo.get_row_count()

    def get_knowledgebase_folder_count(self):
        return self.knowledgebase_repo.get_row_count()

    def get_domain_count(self):
        return self.domain_repo.get_row_count()

    def get_domain_task_count(self, domain:str):
        domain_id = self.domain_repo.get_scalar_where("id", "name", domain)
        return self.task_repo.get_row_count_where_domain_id(domain_id)

    def get_task_parent_id(self, task_id):
        return self.task_repo.get_parent_id(task_id)

    def get_knowledgebase_folder_parent_id(self, knowledgebase_folder_id):
        return self.knowledgebase_repo.get_parent_id(knowledgebase_folder_id)

    def get_current_timebox_length_seconds(self):
        return self.timebox_manager.get_current_timebox_length_seconds()

    def get_current_timebox_length_minutes(self):
        return self.timebox_manager.get_current_timebox_length_minutes()

    def get_current_task_length_seconds(self):
        active_task_id = self.get_active_task_id()
        return self.time_entry_repo.get_task_time_elapsed_seconds(active_task_id)

    def get_task_length_seconds_from_id(self, task_id):
        return self.time_entry_repo.get_task_time_elapsed_seconds(task_id)

    def get_task_created_at(self, task_id):
        return self.task_repo.get_task_created_at(task_id)

    def get_task_completed_at(self, task_id):
        return self.task_repo.get_task_completed_at_ms(task_id)

    def get_period_record_count(self):
        return self.period_repo.get_row_count()

    def get_day_boundary_time_entry_record_count(self):
        return self.day_bounded_time_entry_repo.get_row_count()

    def get_day_boundary_timeboxes_record_count(self):
        return self.day_bounded_timebox_repo.get_row_count()

    def get_time_entry_timebox_id(self, time_entry_id):
        return self.day_bounded_time_entry_repo.get_timebox_id(time_entry_id)

    def get_timebox_task_id(self, timebox_id):
        return self.day_bounded_timebox_repo.get_timebox_task_id(timebox_id)

    def get_temporal_processed_timebox_record_count(self):
        return self.timebox_repo.get_TemporalNormalisation_unprocessed_count()

    def get_daily_task_vector(self, dt : datetime):
        return self.metrics_repo.get_task_vector("day", dt)

    def get_task_duration_distribution(self, period_type: str, period_start_utc : datetime):
        period_id = self.period_repo.get_period_id(period_type, period_start_utc)
        domain_id = self.get_selected_domain_id()
        return self.metrics_repo.get_task_duration_distribution(period_type, period_id, domain_id)

    def get_period_record(self):
        return self.period_repo.get_row_count()

    def get_all_period_ids_for_date(self, dt: datetime):
        return self.period_repo.get_all_period_ids_for_date(dt)

    def get_all_period_ids_for_period_type(self, period_type : str):
        return self.period_repo.get_all_period_ids_for_period_type(period_type)

    def get_selected_task_type(self):
        return self.get_persisted_selected_domain_id()

    def get_task_type(self, task_id):
        return self.task_repo.get_task_type(task_id)

    def get_i18n_language_names(self):
        package = resources.files("kworcs.application.i18n")
        return sorted(
            path.stem
            for path in package.iterdir()
            if path.suffix == ".yml"
        )

    def get_i18n_dialect_names(self, language: str) -> list[str]:
        dialect_dir = resources.files("kworcs.application.i18n").joinpath(
            f"{language}_dialect"
        )
        if not dialect_dir.is_dir(): return []
        dialects = sorted(
            path.stem
            for path in dialect_dir.iterdir()
            if path.is_file() and path.suffix == ".yml"
        )
        return [""] + dialects

    def get_configured_language(self):
        return self.app_config.app_language

    def get_configured_dialect(self):
        return self.app_config.app_dialect

    def get_task_vault_dir(self, task_name=None, task_id=None):
        if task_name and task_id is None:
            task_id = self.get_task_id_from_task_name(task_name)
        domain_id = self.get_selected_domain_id()
        projection_path = self.domain_repo.get_node_path(domain_id)
        task_path = self.get_nodepath(task_id)
        vault_root_dir = self.vault_path_service.task_active_root_fspath()
        task_dir = os.path.join(vault_root_dir, projection_path, task_path)
        return task_dir

    def get_projection_vault_dir(self, projection_id):
        domain_id = self.get_selected_domain_id()
        projection_path = self.domain_repo.get_node_path(domain_id)
        vault_root_dir = self.vault_path_service.task_active_root_fspath()
        projection_vault_dir = os.path.join(vault_root_dir, projection_path)
        return projection_vault_dir

    def get_workbook_path(self, task_name):
        task_dir = self.get_task_vault_dir(task_name)
        workbook_path = os.path.join(task_dir, "Workbook.md")
        return workbook_path

    def get_journal_path(self, task_name):
        task_dir = self.get_task_vault_dir(task_name)
        workbook_path = os.path.join(task_dir, "Journal.md")
        return workbook_path

    def get_vault_active_tasks_folder(self):
        return self.vault_path_service.tasks_active_root()

    def get_vault_root(self):
        return self.vault_path_service.vault_fspath()

    def get_ui_theme(self):
        return self.app_state_repo.get_ui_theme()

    def has_sub_projections(self, domain_id):
        subs = self.domain_repo.get_vector_where("id", "parent_id", domain_id)
        #return subs is not None
        return len(subs) > 0

    def has_associated_tasks(self, domain_id):
        rows = self.task_repo.get_vector_where("id", "projection_id", domain_id)
        return len(rows) > 0

    def has_open_descendants(self, task_id):
        return self.task_repo.has_open_descendants(task_id)

    def get_open_descendants(self, task_id):
        return self.task_repo.get_open_descendants(task_id)

    def get_projection_open_task_count(self, projection_id):
        return self.task_repo.get_projection_open_task_count(projection_id)

    def get_projection_closed_task_count(self, projection_id):
        return self.task_repo.get_projection_closed_task_count(projection_id)

    def get_projection_task_count(self, projection_id):
        return self.task_repo.get_projection_task_count(projection_id)

    def is_task_running(self, task_id):
        return self.get_active_task_id() == task_id

    def is_task_completed(self, task_id):
        return self.task_repo.is_task_completed(task_id)

    def get_task_context(
            self,
            task_id: int,
    ) -> TaskContextDTO:
        if task_id is None: return None
        return TaskContextDTO(
            id = task_id,
            parent_id=self.get_task_parent_id(task_id),
            domain_id= self.get_task_domain_id(task_id),
            name = self.get_task_name(task_id),
            is_running = self.is_task_running(task_id),
            total_time_ms = self.get_task_length_seconds_from_id(task_id),
            timebox_count = self.get_timebox_record_count_for_task_id(task_id),
            time_entry_count=self.get_time_entry_record_count_for_task_id(task_id),
            absence_detection_enabled = self.get_absence_detection_enabled_on_task(task_id),
            is_completed = self.is_task_completed(task_id)
        )

    def get_domain_context(
            self,
            domain_id: int,
    ) -> DomainContextDTO:
        return DomainContextDTO(
            id = domain_id,
            name = self.get_domain_name(domain_id),
            open_task_count = self.get_projection_open_task_count(domain_id),
            closed_task_count = self.get_projection_closed_task_count(domain_id),
            task_count = self.get_projection_task_count(domain_id),
            is_root = self.is_domain_at_root(domain_id)
        )

    def get_knowledgebase_folder_context_DTO(
            self,
            knowledgebase_folder_id: int,
    ) -> FolderDTO:
        return FolderDTO(
            id = knowledgebase_folder_id,
            parent_id = self.get_knowledgebase_folder_parent_id(knowledgebase_folder_id),
            name = self.get_knowledgebase_folder_name(knowledgebase_folder_id),
            is_root = self.is_knowledgebase_folder_at_root(knowledgebase_folder_id)
        )

    def is_domain_at_root(self, projection_id):
        return self.domain_repo.is_node_at_root(projection_id)

    def is_knowledgebase_folder_at_root(self, knowledgebase_folder_id):
        return self.knowledgebase_repo.is_node_at_root(knowledgebase_folder_id)

    def get_fully_qualified_nodepath(self, domain_id, task_id, **kwargs):
        projection_path = self.get_projection_nodepath(domain_id, **kwargs)

        task_path = self.get_nodepath(task_id, **kwargs)
        return f"{projection_path} / {task_path}"

    def get_timebox_record_count_for_task_id(self, task_id):
        return self.timebox_repo.get_row_count_where_task_id(task_id)

    def get_time_entry_record_count_for_task_id(self, task_id):
        return self.time_entry_repo.get_row_count_where_task_id(task_id)

    def get_task_domain_id(self, task_id : int):
        projection_id = self.task_repo.get_scalar_where("projection_id", "id", task_id)
        if projection_id is None:
            return None
        return int(projection_id)

    def vault_file_exists(self, vaultpath):
        vault_base = self.vault_path_service.vault_fspath()
        fs_path = Path(vault_base) / vaultpath
        return fs_path.exists()

    def read_vault_file(self, vaultpath):
        vault_root = self.vault_path_service.vault_fspath()
        fs_path = Path(vault_root) / vaultpath
        if fs_path.exists():
            return fs_path.read_text()
        else:
            return ""

    def get_domain_id(self, domain_name):
        return self.domain_repo.get_scalar_where(
            "id",
            "name",
            domain_name
        )

    def knowledgebase_folder_has_files(self, knowledgebase_folder_id):
        dir_path = self.vault_path_service.knowledgebase_fspath(
            knowledgebase_folder_id
        )
        file_count = len([entry for entry in os.listdir(dir_path) if os.path.isfile(os.path.join(dir_path, entry))])

        return file_count > 0

    def knowledgebase_folder_has_files_or_folders(self, knowledgebase_folder_id):
        dir_path = self.vault_path_service.knowledgebase_fspath(
            knowledgebase_folder_id
        )
        file_count = len([entry for entry in os.listdir(dir_path)])

        return file_count > 0

    def task_has_timeboxes(self, task_id):
        tb_count = self.timebox_repo.get_row_count_where_task_id(task_id)
        return tb_count > 0

    def task_has_documents(self, task_id):
        domain_id = self.get_domain_id_from_task_id(task_id)
        document_dir = self.vault_path_service.task_fspath(domain_id, task_id)
        if not os.path.exists(document_dir):
            return False
        document_count = len([name for name in os.listdir(document_dir) if os.path.isfile(os.path.join(document_dir, name))])
        return document_count > 0


    def task_has_subtasks(self, task_id):
        return self.task_repo.has_sub_tasks(task_id)

    def get_domain_name(self, domain_id):
        return self.domain_repo.get_domain_name(domain_id)

    def get_projected_knowledgebase_hierarchy(self):
        return self.read_model_service.get_projected_knowledgebase_folder_hierarchy()

    def get_knowledgebase_folder_name(self, knowledgebase_folder_id):
        return self.knowledgebase_repo.get_scalar_where_id("name", knowledgebase_folder_id)

    def get_folder_document_dtos(self, knowledgebase_folder_id) -> List[DocumentDto]:
        return self.knowledgebase_document_service.get_folder_document_dtos(knowledgebase_folder_id)

    def get_recent_tasks(self, limit):
        pass

    def get_recent_knowledgebase_document_node_paths(self, limit):
        recently_opened_document_dtos = self.knowledgebase_document_service.get_recently_opened_documents()
        return recently_opened_document_dtos

    def get_selected_knowledgebase_document(self):
        selected_knowledgebase_folder = self.get_selected_knowledgebase_folder()
        return self.knowledgebase_repo.get_scalar_where_id("selected_document_id", selected_knowledgebase_folder)
        


