from pathlib import Path

from kworcs.domain.stateless_services.Obsidian.ObsidianTaskDocumentLaunchService import ObsidianTaskDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskJournalDocumentLaunchService import \
    ObsidianTaskJournalDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskReferenceDocumentLaunchService import \
    ObsidianTaskReferenceDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskWorkbookDocumentLaunchService import \
    ObsidianTaskWorkbookDocumentLaunchService
from kworcs.domain.stateless_services.temporal_normalisation.ResetTemporalNormalisationPeriodsAndMetrics import \
    ResetTemporalNormalisationPeriodsAndMetrics
from kworcs.domain.stateless_services.temporal_normalisation.SessionTemporalNormalisation import \
    SessionTemporalNormalisation
from kworcs.domain.use_case_facades.UseCaseExecutor import UseCaseExecutor

from kworcs.domain.stateless_services.temporal_normalisation.PopulateDateManagerDates import PopulateDateManagerDates
from kworcs.domain.stateless_services.temporal_normalisation.PopulatePeriodRecords import PopulatePeriodRecords
from kworcs.domain.stateless_services.ResetSystemServiceCallStateManager import ResetSystemServiceCallStateManager
from kworcs.domain.stateless_services.temporal_normalisation.SetCurrentTimePeriods import SetCurrentTimePeriods
from kworcs.domain.stateless_services.temporal_normalisation.UpdateTemporalModelService import UpdateTemporalModelService
from kworcs.domain.stateless_services.temporal_normalisation.TimeboxTemporalNormalisation import TimeboxTemporalNormalisation
from kworcs.domain.use_cases.app.SetLastSeenPulse import SetLastSeenPulse
from kworcs.domain.use_cases.app.ToggleAdminMode import ToggleAdminMode
from kworcs.domain.use_cases.configuration.SetSelectedAppLanguage import SetSelectedAppLanguage
from kworcs.domain.use_cases.configuration.SetSelectedVaultLanguage import SetSelectedVaultLanguage
from kworcs.domain.use_cases.data.ImportTextAsNewTasksToSelectedTask import ImportTextAsNewTasksToSelectedTask
from kworcs.domain.use_cases.data.InitialiseApplicationData import InitialiseApplicationData
from kworcs.domain.use_cases.data.RepairAllTemporalRecords import RepairAllTemporalRecords
from kworcs.domain.use_cases.domain.DissolveDomain import DissolveDomain
from kworcs.domain.use_cases.domain.MergeDomain import MergeDomain
from kworcs.domain.use_cases.domain.RenameSelectedDomain import RenameSelectedDomain
from kworcs.domain.use_cases.gui.ToggleDomainExplorerVisible import ToggleDomainExplorerVisible
from kworcs.domain.use_cases.gui.ToggleShowCompletedTasks import ToggleShowCompletedTasks
from kworcs.domain.use_cases.knowledgebase.AddKnowledgebaseFolder import AddKnowledgebaseFolder
from kworcs.domain.use_cases.knowledgebase.SetKnowledgebaseFolderParentId import SetKnowledgebaseFolderParentId
from kworcs.domain.use_cases.knowledgebase.DeleteKnowledgebaseFolder import DeleteKnowledgebaseFolder
from kworcs.domain.use_cases.knowledgebase.MoveKnowledgebaseFolderUp import MoveKnowledgebaseFolderUp
from kworcs.domain.use_cases.knowledgebase.RenameKnowledgebaseFolder import RenameKnowledgebaseFolder
from kworcs.domain.use_cases.knowledgebase.UC_KB_SetSelectedKnowledgebaseDocument import UC_KB_SetSelectedKnowledgebaseDocument
from kworcs.domain.use_cases.knowledgebase.UC_KB_SetSelectedKnowledgebaseFolder import UC_KB_SetSelectedKnowledgebaseFolder
from kworcs.domain.use_cases.obsidian.AddKnowledgebaseWikiLink import AddKnowledgebaseWikiLink
from kworcs.domain.use_cases.obsidian.AddTaskWikiLink import AddTaskWikiLink
from kworcs.domain.use_cases.obsidian.AppendToFile import AppendToFile
from kworcs.domain.use_cases.obsidian.AppendToTaskFile import AppendToTaskFile
from kworcs.domain.use_cases.obsidian.CreateTaskJournalDocument import CreateTaskJournalDocument
from kworcs.domain.use_cases.obsidian.CreateTaskReferenceDocument import CreateTaskReferenceDocument
from kworcs.domain.use_cases.obsidian.CreateTaskWorkbookDocument import CreateTaskWorkbookDocument
from kworcs.domain.use_cases.obsidian.TESTCreateDocumentsInSelectedTask import TESTCreateDocumentsInSelectedTask
from kworcs.domain.use_cases.obsidian.CreateTestKnowledgebaseReferenceDocument import CreateTestKnowledgebaseReferenceDocument
from kworcs.domain.use_cases.obsidian.UC_KB_OpenSelectedDocument import UC_KB_OpenSelectedDocument
from kworcs.domain.use_cases.obsidian.UC_KB_OpenSpecifiedDocument import UC_KB_OpenSpecifiedDocument
from kworcs.domain.use_cases.obsidian.SimpleAddKnowledgebaseReferenceWikiLink import SimpleAddKnowledgebaseReferenceWikiLink
from kworcs.domain.use_cases.obsidian.SimpleAddTaskWikiLink import SimpleAddTaskWikiLink
from kworcs.domain.use_cases.task.PromoteTask import PromoteTask
from kworcs.domain.use_cases.domain.DomainReset import DomainReset
from kworcs.domain.use_cases.domain.SetDomainOnTaskHierarchy import SetDomainOnTaskHierarchy
from kworcs.domain.use_cases.gui.GenerateException import GenerateException
from kworcs.domain.use_cases.gui.SetUiTheme import SetUiTheme
from kworcs.domain.use_cases.domain.AddDomain import AddDomain
from kworcs.domain.use_cases.domain.ChangeDomainParentId import ChangeDomainParentId
from kworcs.domain.use_cases.domain.DeleteDomain import DeleteDomain
from kworcs.domain.use_cases.domain.RenameDomain import RenameDomain
from kworcs.domain.use_cases.obsidian.CreateDocuments import CreateDocuments

from kworcs.domain.use_cases.system_service.EnableSystemNotificationService import EnableSystemNotificationService
from kworcs.domain.use_cases.system_service.DisableSystemNotificationService import DisableSystemNotificationService
from kworcs.domain.use_cases.system_service.EnableObsidianService import EnableObsidianService
from kworcs.domain.use_cases.system_service.DisableObsidianService import DisableObsidianService
from kworcs.domain.use_cases.system_service.EnableAbsenceDetectionService import EnableAbsenceDetectionService
from kworcs.domain.use_cases.system_service.DisableAbsenceDetectionService import DisableAbsenceDetectionService

from kworcs.domain.use_cases.app.CompleteSelectedTask import CompleteSelectedTask
from kworcs.domain.use_cases.app.ResetServiceCalledFlags import ResetServiceCalledFlags
from kworcs.domain.use_cases.data.CommitDB import CommitDB

from kworcs.domain.use_cases.data.PopulateTestDatabaseFromText import PopulateTestDatabaseFromText
from kworcs.domain.use_cases.data.ImportTextAsNewRootTasks import ImportTextAsNewRootTasks
from kworcs.domain.use_cases.data.InitialiseDomainData import InitialiseDomainData

from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchAbsent import FsmDispatchAbsent
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchStartSelectedTask import FsmDispatchStartSelectedTask
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchCompleteCurrentTimeboxAndStartSelected import FsmDispatchCompleteCurrentTimeboxAndStartSelected
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchEndTimebox import FsmDispatchEndTimebox
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchResume import FsmDispatchResume
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchCompleteCurrentTask import FsmDispatchCompleteCurrentTask
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchExpireTimebox import FsmDispatchExpireTimebox

from kworcs.domain.use_cases.task.SetSelectedTask import SetSelectedTask
from kworcs.domain.use_cases.gui.PersistWindowDimensionsAndPosition import PersistWindowDimensionsAndPosition
from kworcs.domain.use_cases.domain.MoveDomainUp import MoveDomainUp
from kworcs.domain.use_cases.task.DeleteTask import DeleteTask
from kworcs.domain.use_cases.task.MoveTaskUp import MoveTaskUp

from kworcs.domain.use_cases.task.AddTask import AddTask
from kworcs.domain.use_cases.task.ChangeTaskParentId import ChangeTaskParentId
from kworcs.domain.use_cases.task.RenameTask import RenameTask
from kworcs.domain.use_cases.gui.SetSelectedDomain import SetSelectedDomain
from kworcs.domain.use_cases.task.SetTaskDomain import SetTaskDomain
from kworcs.domain.use_cases.task.ToggleAbsenceDetectionOnTask import ToggleAbsenceDetectionOnTask
from kworcs.domain.use_cases.task.UncompleteTask import UncompleteTask
from kworcs.infrastructure.bootstrap.DomainBootstrapper import DomainBootstrapper
from kworcs.infrastructure.database.services.DatabasePatchService import DatabasePatchService
from kworcs.infrastructure.database.services.DatabaseRecordDeletionService import DatabaseRecordDeletionService
from kworcs.infrastructure.database.services.DatabaseRepairService import DatabaseRepairService
from kworcs.infrastructure.database.services.SetTimezoneOnAllRecords import SetTimezoneOnAllRecords


class UseCases:
    def __init__(self, executor: UseCaseExecutor):
        self._executor = executor

    ####################################################################################################################
    # TASK 
    ####################################################################################################################
    def add_task(self, task_name, parent_id, domain_id): self._executor.execute(AddTask, task_name, parent_id, domain_id); return self
    def rename_task(self, task_id, new_name): self._executor.execute(RenameTask, task_id, new_name); return self
    def change_task_parent_id(self, task_ids, new_parent_id): self._executor.execute(ChangeTaskParentId, task_ids, new_parent_id); return self
    def toggle_enable_absence_detection_on_task(self, task_ids): self._executor.execute(ToggleAbsenceDetectionOnTask, task_ids); return self
    def move_task_up(self, task_ids): self._executor.execute(MoveTaskUp, task_ids); return self
    def delete_task(self, domain_id, task_ids): self._executor.execute(DeleteTask, domain_id, task_ids); return self
    def promote_task(self, domain_id, task_ids): self._executor.execute(PromoteTask, domain_id, task_ids); return self
    def uncomplete_task(self, task_id): self._executor.execute(UncompleteTask, task_id); return self
    def set_task_domain(self, task_id, domain_id): self._executor.execute(SetTaskDomain, task_id, domain_id); return self
    def set_selected_task(self, task_id, domain_id): self._executor.execute(SetSelectedTask, task_id, domain_id); return self
    def complete_selected_task(self): self._executor.execute(CompleteSelectedTask); return self
    def set_domain_on_task_hierarchy(self, task_id: int, domain_id: int): self._executor.execute(SetDomainOnTaskHierarchy, task_id, domain_id); return self

    # ----------------------------------------------------------------------------------------------------------------
    # def open_task_document(self, projection_id, task_id): self._executor.execute(
    #     ObsidianTaskDocumentLaunchService,
    #     projection_id, task_id); return self

    def open_task_workbook_document(self, projection_id, task_id): self._executor.execute(
        ObsidianTaskWorkbookDocumentLaunchService,
        projection_id, task_id); return self

    def open_task_reference_document(self, projection_id, task_id): self._executor.execute(
        ObsidianTaskReferenceDocumentLaunchService,
        projection_id, task_id); return self

    def open_task_journal_document(self, projection_id, task_id): self._executor.execute(
        ObsidianTaskJournalDocumentLaunchService,
        projection_id, task_id); return self

    # ----------------------------------------------------------------------------------------------------------------

    def create_task_documents(self, domain_id : int | None = None, task_id : int | None = None): self._executor.execute(
        CreateDocuments,
        domain_id, task_id); return self

    def create_task_workbook_document(self, domain_id : int | None = None, task_id : int | None = None): self._executor.execute(
        CreateTaskWorkbookDocument,
        domain_id, task_id); return self

    def create_task_reference_document(self, domain_id : int | None = None, task_id : int | None = None): self._executor.execute(
        CreateTaskReferenceDocument,
        domain_id, task_id); return self

    def create_task_journal_document(self, domain_id : int | None = None, task_id : int | None = None): self._executor.execute(
        CreateTaskJournalDocument,
        domain_id, task_id); return self




    def add_task_wiki_link(self, *args, **kwargs): self._executor.execute(AddTaskWikiLink, *args, **kwargs); return self
    def simple_add_task_wikilink(self, *args, **kwargs): self._executor.execute(SimpleAddTaskWikiLink, *args, **kwargs); return self

    def fsm_dispatch_start_selected_task(self): self._executor.execute(FsmDispatchStartSelectedTask); return self
    def fsm_dispatch_end_current_timebox_and_start_selected(self): self._executor.execute(FsmDispatchCompleteCurrentTimeboxAndStartSelected); return self
    def fsm_dispatch_end_timebox(self): self._executor.execute(FsmDispatchEndTimebox); return self
    def fsm_dispatch_absent(self): self._executor.execute(FsmDispatchAbsent); return self
    def fsm_dispatch_resume(self): self._executor.execute(FsmDispatchResume); return self
    def fsm_dispatch_complete_current_task(self): self._executor.execute(FsmDispatchCompleteCurrentTask); return self
    def fsm_dispatch_expire_timebox(self): self._executor.execute(FsmDispatchExpireTimebox); return self

    def toggle_show_completed(self): self._executor.execute(ToggleShowCompletedTasks); return self

        # used only in tests
    def TEST_create_task_documents_in_selected_task(self): self._executor.execute(
        TESTCreateDocumentsInSelectedTask); return self
    ####################################################################################################################
    # DOMAIN 
    ####################################################################################################################
    def rename_domain(self, domain_id, new_name): self._executor.execute(RenameDomain, domain_id, new_name); return self
    def rename_selected_domain(self, new_name): self._executor.execute(RenameSelectedDomain, new_name); return self
    def change_domain_parent_id(self, domain_ids, new_parent_id): self._executor.execute(ChangeDomainParentId, domain_ids, new_parent_id); return self
    def add_domain(self, parent_domain_id, domain_name): self._executor.execute(AddDomain, parent_domain_id, domain_name); return self
    def delete_domain(self, selected_domain_id): self._executor.execute(DeleteDomain, selected_domain_id); return self
    def set_selected_domain(self, domain_id): self._executor.execute(SetSelectedDomain, domain_id); return self
    def domain_reset(self): self._executor.execute(DomainReset)
    def move_domain_up(self, task_id): self._executor.execute(MoveDomainUp, task_id); return self
    def dissolve_domain(self, domain_id): self._executor.execute(DissolveDomain, domain_id); return self
    def merge_domain(self, selected_domain_id, target_domain_id): self._executor.execute(MergeDomain, selected_domain_id, target_domain_id); return self
    def toggle_domain_explorer_visible(self):
        self._executor.execute(ToggleDomainExplorerVisible); return self
    ####################################################################################################################
    # KNOWLEDGE BASE 
    ####################################################################################################################
    def add_knowledgebase_folder(self, name, parent_id): self._executor.execute(AddKnowledgebaseFolder, name, parent_id); return self
    def set_selected_knowledgebase_folder(self, knowledgebase_folder_id): self._executor.execute(UC_KB_SetSelectedKnowledgebaseFolder, knowledgebase_folder_id); return self
    def set_knowledgebase_folder_parent_id(self, knowledgebase_folder_ids, new_parent_id): self._executor.execute(SetKnowledgebaseFolderParentId, knowledgebase_folder_ids, new_parent_id); return self
    def rename_knowledgebase_folder(self, knowledgebase_folder_id, new_name): self._executor.execute(RenameKnowledgebaseFolder, knowledgebase_folder_id, new_name); return self
    # def open_knowledgebase_folder_document(self, projection_id, knowledgebase_folder_id, create_if_not_exit=False): self._executor.execute(ObsidianLaunchService, projection_id, knowledgebase_folder_id, create_if_not_exit); return self
    def move_knowledgebase_folder_up(self, knowledgebase_folder_ids): self._executor.execute(MoveKnowledgebaseFolderUp, knowledgebase_folder_ids); return self
    def delete_knowledgebase_folder(self, knowledgebase_folder_ids): self._executor.execute(DeleteKnowledgebaseFolder, knowledgebase_folder_ids); return self
    # def promote_knowledgebase_folder(self, domain_id, knowledgebase_folder_ids): self._executor.execute(PromoteKnowledgeElement, domain_id, knowledgebase_folder_ids); return self
    # def set_knowledgebase_folder_domain(self, knowledgebase_folder_id, domain_id): self._executor.execute(SetKnowledgeElementDomain, knowledgebase_folder_id, domain_id); return self
    # def create_knowledgebase_folder_named_reference_document(self, domain_id, knowledgebase_folder_id, filename): self._executor.execute(
    #     CreateKnowledgebaseNamedReferenceDocument, domain_id, knowledgebase_folder_id, filename); return self
    def add_knowledgebase_folder_wiki_link(self, document_knowledgebase_folder_id,
            document_filename,
            referenced_knowledgebase_folder_id,
            reference_filename,
            text_before_reference,
            text_after_reference):
        self._executor.execute(AddKnowledgebaseWikiLink, document_knowledgebase_folder_id,
            document_filename,
            referenced_knowledgebase_folder_id,
            reference_filename,
            text_before_reference,
            text_after_reference); return self
    def simple_add_knowledgebase_reference_wikilink(self, document_knowledgebase_folder_id, referenced_knowledgebase_folder_id):
        self._executor.execute(
            SimpleAddKnowledgebaseReferenceWikiLink,
            document_knowledgebase_folder_id, referenced_knowledgebase_folder_id
        ); return self

    def open_selected_knowledgebase_document(self):
        self._executor.execute(
            UC_KB_OpenSelectedDocument
        ); return self

    def open_knowledgebase_document(self, knowledgebase_folder_id, document_id):
        self._executor.execute(
            UC_KB_OpenSpecifiedDocument,
            knowledgebase_folder_id, document_id
        ); return self

    def set_selected_knowledgebase_document(self, knowledgebase_folder_id, document_id):
        self._executor.execute(
            UC_KB_SetSelectedKnowledgebaseDocument,
            knowledgebase_folder_id, document_id
        ); return self

    def uc_kb_set_selected_folder(self, knowledgebase_folder_id: int):
        self._executor.execute(
            UC_KB_SetSelectedKnowledgebaseFolder,
            knowledgebase_folder_id
        ); return self

    ###### used by tests only
    def test__create_knowledgebase_folder_reference_document(self, knowledgebase_folder_id):
        self._executor.execute(
            CreateTestKnowledgebaseReferenceDocument, knowledgebase_folder_id
        ); return self

####################################################################################################################
    # FILE
    ####################################################################################################################
    def append_to_file(self, filepath: Path, text : str): self._executor.execute(AppendToFile, filepath, text); return self
    def append_to_task_file(self, projection_id : int, task_id : int, filename: str, text : str): self._executor.execute(AppendToTaskFile, projection_id, task_id, filename, text); return self

    ####################################################################################################################
    # DATA 
    ####################################################################################################################
    def timebox_temporal_normalisation(self): self._executor.execute(TimeboxTemporalNormalisation); return self
    def session_temporal_normalisation(self): self._executor.execute(SessionTemporalNormalisation); return self
    def update_temporal_model(self): self._executor.execute(UpdateTemporalModelService); return self
    def set_current_time_periods(self): self._executor.execute(SetCurrentTimePeriods); return self
    def populate_period_records(self): self._executor.execute(PopulatePeriodRecords); return self
    def populate_date_manager_records(self): self._executor.execute(PopulateDateManagerDates); return self
    def import_text_as_new_root(self, text): self._executor.execute(ImportTextAsNewRootTasks, text); return self

    def import_text_as_tasks_to_selected_task(self, text): self._executor.execute(ImportTextAsNewTasksToSelectedTask, text); return self


    def reset_temporal_normalisation_periods_and_metrics(self): self._executor.execute(ResetTemporalNormalisationPeriodsAndMetrics); return self
    def repair_database(self): self._executor.execute(DatabaseRepairService); return self
    def patch_database(self): self._executor.execute(DatabasePatchService); return self
    def delete_marked_records(self): self._executor.execute(DatabaseRecordDeletionService); return self
    def set_timezone_on_all_records(self, new_timezone_id : int): self._executor.execute(SetTimezoneOnAllRecords, new_timezone_id); return self
    def bootstrap_domains(self): self._executor.execute(DomainBootstrapper); return self
    def repair_all_temporal_records(self): self._executor.execute(RepairAllTemporalRecords); return self
    def initialise_domain_data(self): self._executor.execute(InitialiseDomainData); return self

    def initialise_application_data(self): self._executor.execute(InitialiseApplicationData); return self
    def commit_db(self): self._executor.execute(CommitDB); return self

    ####################################################################################################################
    # UI 
    ####################################################################################################################
    def persist_window_dimensions_and_position(self, width, height, x, y): self._executor.execute(PersistWindowDimensionsAndPosition, width, height, x, y); return self
    def generate_exception(self): self._executor.execute(GenerateException); return self
    def set_ui_theme(self, theme : str): self._executor.execute(SetUiTheme, theme); return self
    def set_selected_app_language(self, selected_language, dialect=None): self._executor.execute(SetSelectedAppLanguage, selected_language, dialect); return self
    def set_selected_vault_language(self, selected_language, dialect=None): self._executor.execute(SetSelectedVaultLanguage, selected_language, dialect); return self
    def set_last_seen_pulse(self): self._executor.execute(SetLastSeenPulse); return self
    def toggle_admin_mode(self): self._executor.execute(ToggleAdminMode); return self

    ####################################################################################################################
    # TEST DATA / SERVICES
    ####################################################################################################################
    def populateTestDatabase_from_text(self):
        self._executor.execute(PopulateTestDatabaseFromText);
        self._executor.execute(InitialiseDomainData); return self
    def reset_system_service_call_state_manager(self): self._executor.execute(ResetSystemServiceCallStateManager); return self
    def enable_system_notification_service(self): self._executor.execute(EnableSystemNotificationService); return self
    def disable_system_notification_service(self): self._executor.execute(DisableSystemNotificationService); return self
    def enable_obsidian_service(self): self._executor.execute(EnableObsidianService); return self
    def disable_obsidian_service(self): self._executor.execute(DisableObsidianService); return self
    def enable_absence_detection_service(self): self._executor.execute(EnableAbsenceDetectionService); return self
    def disable_absence_detection_service(self): self._executor.execute(DisableAbsenceDetectionService); return self
    def reset_service_called_flags(self): self._executor.execute(ResetServiceCalledFlags); return self
    # def dispatch_timebox_expired_notification(self): self._executor.execute(TimeboxNotification); return self


