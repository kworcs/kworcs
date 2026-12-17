import punq
import sys
import os
import logging
from logging.handlers import TimedRotatingFileHandler

from kworcs.application.ApplicationServices.AbsenceDetectionLifecyclePolicy import AbsenceDetectionLifecyclePolicy
from kworcs.application.ApplicationServices.SessionMgr import SessionMgr
from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.ApplicationServices.ArchiveTaskDocumentsApplicationService import \
    ArchiveTaskDocumentsApplicationService
from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.application.ApplicationServices.UnarchiveTaskDocumentsApplicationService import \
    UnarchiveTaskDocumentsApplicationService
from kworcs.application.Events.publishers.KnowledgebaseSelectionChangedPublisher import \
    KnowledgebaseSelectionChangedPublisher
from kworcs.application.Events.publishers.KnowledgebaseHierarchyChangedPublisher import KnowledgebaseHierarchyChangedPublisher
from kworcs.application.Events.publishers.LanguageChangedPublisher import LanguageChangedPublisher
from kworcs.application.Events.publishers.ObsidianNotInstalledPublisher import ObsidianNotInstalledPublisher
from kworcs.application.Events.publishers.ObsidianRestartRequiredPublisher import ObsidianRestartRequiredPublisher
from kworcs.application.Events.publishers.ObsidianVaultNotConfiguredPublisher import ObsidianVaultNotConfiguredPublisher

from kworcs.application.Events.publishers.DomainSelectionChangedPublisher import DomainSelectionChangedPublisher
from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.application.Events.publishers.RecentKnowledgebaseDocumentsChangedPublisher import \
    RecentKnowledgebaseDocumentsChangedPublisher
from kworcs.application.Events.publishers.RecentTasksChangedPublisher import RecentTasksChangedPublisher
from kworcs.application.Logging.LogConfig import LogConfig
from kworcs.application.i18n.Localizer import AppLocalizer, VaultLocalizer
from kworcs.domain.event_publishers.AdminModeChangedEventPublisher import AdminModeChangedEventPublisher
from kworcs.domain.event_publishers.AppEndedPublisher import AppEndedPublisher
from kworcs.domain.event_publishers.DomainExplorerPublisher import DomainExplorerPublisher
from kworcs.domain.event_publishers.ShowCompletedTasksPublisher import ShowCompletedTasksPublisher
from kworcs.domain.event_publishers.TextImportedToNewRootEventPublisher import TextImportedToNewRootEventPublisher
from kworcs.domain.event_publishers.TextImportedToSelectedTaskEventPublisher import \
    TextImportedToSelectedTaskEventPublisher
from kworcs.domain.event_publishers.ThemeChangedPublisher import ThemeChangedPublisher
from kworcs.domain.event_publishers.TimeboxStartedPublisher import TimeboxStartedPublisher
from kworcs.domain.events.HeartbeatEvent import HeartbeatEvent
from kworcs.domain.stateless_services.CreateIdFileService import CreateIdFileService
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentCreationService import \
    KnowledgebaseDocumentCreationService
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentService import \
    KnowledgebaseDocumentService
from kworcs.domain.stateless_services.DocumentManagement.MarkdownDocumentCreationAndAppendService import \
    MarkdownDocumentCreationAndAppendService
from kworcs.domain.stateless_services.Obsidian.ObsidianDocumentLaunchService import ObsidianDocumentLaunchService
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseReferenceDocumentCreationService import KnowledgebaseReferenceDocumentCreationService
from kworcs.domain.stateless_services.Obsidian.ObsidianMoveDomainService import ObsidianMoveDomainService
from kworcs.domain.stateless_services.Obsidian.ObsidianMoveTaskDirService import ObsidianMoveTaskDirService
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskJournalDocumentLaunchService import \
    ObsidianTaskJournalDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskReferenceDocumentLaunchService import \
    ObsidianTaskReferenceDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskWorkbookDocumentLaunchService import \
    ObsidianTaskWorkbookDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.TimeboxStatePathUpdateService import TimeboxStatePathUpdateService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkArchiveUpdateService import WikiLinkArchiveUpdateService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkGeneralUpdateService import WikiLinkGeneralUpdateService
from kworcs.domain.stateless_services.Obsidian.ObsidianConfigurationService import ObsidianConfigurationService
from kworcs.domain.stateless_services.Obsidian.ObsidianRenameTaskService import ObsidianRenameTaskService

from kworcs.domain.stateless_services.Obsidian.ObsidianDocumentCleanupService import ObsidianDocumentCleanupService
from kworcs.domain.stateless_services.Obsidian.ObsidianDocumentStateCaptureService import ObsidianDocumentStateCaptureService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.TaskTripleDocumentCreationAndAppendService import TaskTripleDocumentCreationAndAppendService
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskDocumentLaunchService import ObsidianTaskDocumentLaunchService
from kworcs.domain.stateless_services.DocumentManagement.VaultArchiveService import VaultArchiveService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultDomainTransform import VaultDomainTransform
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultKnowledgebaseTransform import VaultKnowledgebaseTransform
from kworcs.domain.stateless_services.Vault.VaultNodepathTransform import VaultNodepathTransform
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultTaskTransform import VaultTaskTransform
from kworcs.domain.stateless_services.file_system.FilesystemService import FilesystemService

from kworcs.domain.stateless_services.temporal_normalisation.PopulateDateManagerDates import PopulateDateManagerDates
from kworcs.domain.stateless_services.temporal_normalisation.PopulatePeriodRecords import PopulatePeriodRecords
from kworcs.domain.stateless_services.ResetSystemServiceCallStateManager import ResetSystemServiceCallStateManager
from kworcs.domain.stateless_services.temporal_normalisation.ResetTemporalNormalisationPeriodsAndMetrics import \
    ResetTemporalNormalisationPeriodsAndMetrics
from kworcs.domain.stateless_services.temporal_normalisation.SessionTemporalNormalisation import \
    SessionTemporalNormalisation
from kworcs.domain.stateless_services.temporal_normalisation.SetCurrentTimePeriods import SetCurrentTimePeriods
from kworcs.domain.stateless_services.temporal_normalisation.UpdateTemporalModelService import UpdateTemporalModelService
from kworcs.application.Logging.LogManager import LogManager
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.file_system.TimeboxDocumentStateFilesystemService import TimeboxDocumentStateFilesystemService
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
from kworcs.domain.use_cases.domain.SetDomainOnTaskHierarchyAndRemoveRoot import SetDomainOnTaskHierarchyAndRemoveRoot
from kworcs.domain.use_cases.domain.TimezoneMgr import TimezoneMgr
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
from kworcs.domain.use_cases.obsidian.CreateTaskJournalDocument import CreateTaskJournalDocument
from kworcs.domain.use_cases.obsidian.CreateTaskReferenceDocument import CreateTaskReferenceDocument
from kworcs.domain.use_cases.obsidian.CreateTaskWorkbookDocument import CreateTaskWorkbookDocument
from kworcs.domain.use_cases.obsidian.UC_KB_OpenSpecifiedDocument import UC_KB_OpenSpecifiedDocument
from kworcs.domain.use_cases.obsidian.TESTCreateDocumentsInSelectedTask import TESTCreateDocumentsInSelectedTask
from kworcs.domain.use_cases.obsidian.CreateTestKnowledgebaseReferenceDocument import CreateTestKnowledgebaseReferenceDocument
from kworcs.domain.use_cases.obsidian.UC_KB_OpenSelectedDocument import UC_KB_OpenSelectedDocument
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
from kworcs.domain.use_cases.system_service.EnableSystemNotificationService import EnableSystemNotificationService
from kworcs.domain.use_cases.system_service.DisableSystemNotificationService import DisableSystemNotificationService
from kworcs.domain.use_cases.system_service.EnableObsidianService import EnableObsidianService
from kworcs.domain.use_cases.system_service.DisableObsidianService import DisableObsidianService
from kworcs.domain.use_cases.system_service.EnableAbsenceDetectionService import EnableAbsenceDetectionService
from kworcs.domain.use_cases.system_service.DisableAbsenceDetectionService import DisableAbsenceDetectionService

from kworcs.domain.use_cases.app.CompleteSelectedTask import CompleteSelectedTask
from kworcs.domain.use_cases.app.ResetServiceCalledFlags import ResetServiceCalledFlags

from kworcs.domain.stateless_services.temporal_normalisation.TimeboxTemporalNormalisation import TimeboxTemporalNormalisation
from kworcs.domain.use_cases.data.CommitDB import CommitDB

from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchAbsent import FsmDispatchAbsent
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchStartSelectedTask import FsmDispatchStartSelectedTask
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchCompleteCurrentTimeboxAndStartSelected import FsmDispatchCompleteCurrentTimeboxAndStartSelected
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchEndTimebox import FsmDispatchEndTimebox
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchResume import FsmDispatchResume
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchCompleteCurrentTask import FsmDispatchCompleteCurrentTask
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchExpireTimebox import FsmDispatchExpireTimebox

from kworcs.domain.use_cases.task.SetSelectedTask import SetSelectedTask
from kworcs.domain.use_cases.gui.SaveSashPosition import SaveSashPosition
from kworcs.domain.use_cases.gui.PersistWindowDimensionsAndPosition import PersistWindowDimensionsAndPosition

from kworcs.domain.use_cases.post_fsm.Absent import Absent
from kworcs.domain.use_cases.post_fsm.CompleteCurrentTask import CompleteCurrentTask
from kworcs.domain.use_cases.post_fsm.EndCurrentTimeboxAndStartSelectedTimebox import EndCurrentTimeboxAndStartSelectedTimebox
from kworcs.domain.use_cases.post_fsm.EndTimebox import EndTimebox
from kworcs.domain.use_cases.post_fsm.ResumeFromAbsent import ResumeFromAbsent
from kworcs.domain.use_cases.post_fsm.StartSelectedTask import StartSelectedTask
from kworcs.domain.use_cases.task.DeleteTask import DeleteTask
from kworcs.domain.use_cases.task.MoveTaskUp import MoveTaskUp
from kworcs.domain.use_cases.domain.MoveDomainUp import MoveDomainUp

from kworcs.domain.use_cases.task.AddTask import AddTask
from kworcs.domain.use_cases.task.ChangeTaskParentId import ChangeTaskParentId
from kworcs.domain.use_cases.task.RenameTask import RenameTask
from kworcs.domain.use_cases.gui.SetSelectedDomain import SetSelectedDomain
from kworcs.domain.use_cases.task.SetTaskDomain import SetTaskDomain

from kworcs.domain.use_case_facades.PostFsmUseCases import PostFsmUseCases
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.domain.stateful_services.PeriodManager import PeriodManager
from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager
from kworcs.domain.entities.Clock import RealClock, Clock
from kworcs.domain.use_cases.task.ToggleAbsenceDetectionOnTask import ToggleAbsenceDetectionOnTask
from kworcs.domain.use_cases.task.UncompleteTask import UncompleteTask
from kworcs.infrastructure.bootstrap.DomainBootstrapper import DomainBootstrapper
from kworcs.infrastructure.database.DbConnection import SqlLite3Connection, DbConnection
from kworcs.infrastructure.database.repositories.DayBoundedSessionRepo import DayBoundedSessionRepo
from kworcs.infrastructure.database.repositories.DayBoundedAbsenceRepo import DayBoundedAbsenceRepo
from kworcs.infrastructure.database.repositories.DocumentRepo import DocumentRepo
from kworcs.infrastructure.database.repositories.HierarchyRepo import HierarchyRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseDocumentOwnershipRepo import \
    KnowledgebaseDocumentOwnershipRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo
from kworcs.infrastructure.database.repositories.ReadModelService import ReadModelService
from kworcs.infrastructure.database.repositories.SessionRepo import SessionRepo
from kworcs.infrastructure.database.repositories.TaskDocumentOwnershipRepo import TaskDocumentOwnershipRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo
from kworcs.infrastructure.database.repositories.DailyTaskStatsRepo import DailyTaskStatsRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeboxRepo import DayBoundedTimeboxRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeEntryRepo import DayBoundedTimeEntryRepo
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from kworcs.infrastructure.database.repositories.AbsenceRepo import AbsenceRepo
from kworcs.infrastructure.database.repositories.TimezoneRepo import TimezoneRepo
from kworcs.infrastructure.events.TemporalEventHandler import TemporalEventHandler
from kworcs.infrastructure.events.dispatcher.ImmediateDispatcher import ImmediateDispatcher
from kworcs.infrastructure.events.dispatcher.InvocationDispatcher import InvocationDispatcher
from kworcs.infrastructure.file_repository.TimeboxDocumentRevertRepository import TimeboxDocumentRevertRepository
from kworcs.infrastructure.file_repository.ObsidianVaultRepository import ObsidianVaultRepository
from kworcs.infrastructure.events.TemporalEventScheduler import TemporalEventScheduler
from kworcs.infrastructure.database.services.DatabasePatchService import DatabasePatchService
from kworcs.infrastructure.database.services.DatabaseRecordDeletionService import DatabaseRecordDeletionService
from kworcs.infrastructure.database.services.DatabaseRepairService import DatabaseRepairService
from kworcs.infrastructure.database.services.SetTimezoneOnAllRecords import SetTimezoneOnAllRecords

from kworcs.interface_adapters.interface_adapters import (
    KB_CTL__ContextPanel_DocumentsTab__OpenSelectedDocument_01,
    KB_CTL__ContextPanel_DocumentsTab__SelectionChanged_02,
    KB_CTL__ContextPanel_DocumentsTab_DoubleClick__OpenSelectedDocument_03,
    KB_CTL__RecentDocumentsMenu__OpenSpecifiedDocument_04,
    TASK_CTL__TaskContextPanel_HamburgerMenu__StartTask_01,
    TASK_CTL__TaskContextPanel_OperationsButton__StartTask_02,
    TASK_CTL__TaskContextPanel_DocumentsTab__OpenDocument_03,
    TASK_CTL__RecentTasksMenu__StartTask_04,
    TASK_CTL__TreePanel_ContextMenu__StartTask_05,
)
from kworcs.interface_adapters.use_cases import (
    KB_UC__RecentDocumentsMenu__OpenSpecifiedDocument_04
)
from kworcs.ui.GuiRoot import GuiRoot

from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Events.publishers.AppDimensionsChangePublisher import AppDimensionsChangePublisher
from kworcs.application.Events.publishers.DatePeriodsUpdatedPublisher import DatePeriodsUpdatedPublisher

from kworcs.domain.use_cases.data.PopulateTestDatabaseFromText import PopulateTestDatabaseFromText
from kworcs.domain.use_cases.data.ImportTextAsNewRootTasks import ImportTextAsNewRootTasks
from kworcs.domain.use_cases.data.InitialiseDomainData import InitialiseDomainData
from kworcs.domain.use_case_facades.UseCaseExecutor import UseCaseExecutor
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.domain.fsm.TaskManagerFSMDispatcher import TaskManagerFSMDispatcher
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.application.ApplicationServices.TaskLifecycleDomainCoordinator import TaskLifecycleDomainCoordinator
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateless_services.SystemNotifierService import SystemNotifierService
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.stateful_services.AbsenceDetectionService import AbsenceDetectionService
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator
from kworcs.domain.use_cases.obsidian.CreateDocuments import CreateDocuments
from kworcs.ui.DomainPanel.DomainSelectionMenu import DomainSelectionMenu
from kworcs.ui.ReportsTab.DailyOverviewService import DailyOverviewService
from kworcs.ui.dialogs.ImportTextDialog import ImportTextDialog
from kworcs.ui.lib.WidgetFactory import WidgetFactory


class AppFactory:

    @classmethod
    def resolve_environment(cls, argv):
        env = os.getenv("KWORCS_ENV")
        if env == "test":
            return Environment.TEST
        elif env == "dev":
            return Environment.DEV
        elif env == "stage":
            return Environment.STAGE

        if argv is None: argv = sys.argv[1:]
        if "--test" in argv:
            return Environment.TEST
        elif "--dev" in argv:
            return Environment.DEV
        elif "--stage" in argv:
            return Environment.STAGE
        else:
            return Environment.USER

    @classmethod
    def get_app_config(cls, env: Environment, environment_paths: EnvironmentPaths):
        match env:
            case Environment.TEST:
                return AppConfig.resolve_test_config()
            case Environment.DEV:
                return AppConfig.resolve_dev_config()
            case Environment.STAGE:
                return AppConfig.resolve_stage_config()
            case Environment.USER:
                return AppConfig.resolve_installation_config(environment_paths)


    @classmethod
    def initialise_di_container(
            cls,
            app_config : AppConfig,
            log_config : LogConfig,
            env : Environment,
            environment_paths : EnvironmentPaths,
            initialise_empty_db=False,
            clock: Clock | None = None
    ):
        if clock is None: clock = RealClock()
        container = AppFactory.build_DI_container(
            app_config, log_config, env, environment_paths, clock
        )
        if env == Environment.TEST and not initialise_empty_db:
            use_cases = container.resolve(UseCases)
            use_cases.populateTestDatabase_from_text()
        return container

    @classmethod
    def build_DI_container(
            cls,
            app_config : AppConfig,
            log_config: LogConfig,
            env : Environment,
            environment_paths: EnvironmentPaths,
            clock : Clock):
        AppFactory.configure_logging(environment_paths)
        container = punq.Container()

        # --- Singletons, construct only once, stateful ---
        for singleton_class in [

            # General
            EventBus, LogManager, UseCaseExecutor, SqlLite3Connection,
            AppLocalizer, VaultLocalizer, SessionMgr,

            # Managers
            SystemServiceCallStateManager, PeriodManager, ResetSystemServiceCallStateManager, SelectionManager,
            TimeboxManager, TaskManagerFSM, TimezoneMgr,

            # GUI
            GuiRoot, AbsenceDetectionService, ThemeMgr,

            # Event handling
            TemporalEventHandler,
        ]:
            container.register(singleton_class, scope=punq.Scope.singleton)

        for transient_class in [

            # General
            AppQuery,

            # Interface Adapters
            KB_CTL__ContextPanel_DocumentsTab__OpenSelectedDocument_01,
            KB_CTL__ContextPanel_DocumentsTab__SelectionChanged_02,
            KB_CTL__ContextPanel_DocumentsTab_DoubleClick__OpenSelectedDocument_03,
            KB_CTL__RecentDocumentsMenu__OpenSpecifiedDocument_04,
            TASK_CTL__TaskContextPanel_HamburgerMenu__StartTask_01,
            TASK_CTL__TaskContextPanel_OperationsButton__StartTask_02,
            TASK_CTL__TaskContextPanel_DocumentsTab__OpenDocument_03,
            TASK_CTL__RecentTasksMenu__StartTask_04,
            TASK_CTL__TreePanel_ContextMenu__StartTask_05,

            # Interface adapter use cases
            KB_UC__RecentDocumentsMenu__OpenSpecifiedDocument_04,

            # Application orchestration
            ArchiveTaskDocumentsApplicationService,
            UnarchiveTaskDocumentsApplicationService,
            VaultArchiveService,
            WikiLinkArchiveUpdateService,
            WikiLinkGeneralUpdateService,
            ObsidianVaultRepository,
            AbsenceDetectionLifecyclePolicy,
            DomainBootstrapper,

            # Services
            SystemNotifierService, TaskLifecycleDomainCoordinator, ReadModelService, TaskTripleDocumentCreationAndAppendService,

            ObsidianTaskDocumentLaunchService, ObsidianDocumentLaunchService,

            ObsidianTaskWorkbookDocumentLaunchService,
            ObsidianTaskReferenceDocumentLaunchService,
            ObsidianTaskJournalDocumentLaunchService,

            ObsidianConfigurationService, ObsidianRenameTaskService, ObsidianMoveTaskDirService,
            ObsidianMoveDomainService, TimeboxStatePathUpdateService, ToggleAdminMode, DailyOverviewService, FilesystemService,

            # Publishers
            TaskSelectionChangedPublisher, TaskHierarchyChangedPublisher, AppDimensionsChangePublisher,
            DatePeriodsUpdatedPublisher, RecentTasksChangedPublisher, ObsidianNotInstalledPublisher,
            ObsidianVaultNotConfiguredPublisher, LanguageChangedPublisher,
            ObsidianRestartRequiredPublisher, TimeboxStartedPublisher,
            DomainHierarchyChangedPublisher, DomainSelectionChangedPublisher, AdminModeChangedEventPublisher, KnowledgebaseHierarchyChangedPublisher, ThemeChangedPublisher, AppEndedPublisher,
            DomainExplorerPublisher,

            TextImportedToNewRootEventPublisher,
            TextImportedToSelectedTaskEventPublisher,

        # System service use cases
            EnableSystemNotificationService, DisableSystemNotificationService, EnableObsidianService, DisableObsidianService,
            EnableAbsenceDetectionService, DisableAbsenceDetectionService, ResetServiceCalledFlags,
            CreateIdFileService,

            # Dispatcher
            TaskManagerFSMDispatcher,
            ImmediateDispatcher, InvocationDispatcher,

            # FSM dispatch use cases
            FsmDispatchStartSelectedTask, FsmDispatchCompleteCurrentTimeboxAndStartSelected, FsmDispatchEndTimebox,
            FsmDispatchAbsent, FsmDispatchResume, FsmDispatchCompleteCurrentTask, FsmDispatchExpireTimebox,

            # Post FSM use cases
            EndCurrentTimeboxAndStartSelectedTimebox, StartSelectedTask, Absent, ResumeFromAbsent, EndTimebox, CompleteCurrentTask,

            # App use cases
            CompleteSelectedTask,
            SetLastSeenPulse,

            # Data use cases
            ImportTextAsNewRootTasks, ImportTextAsNewTasksToSelectedTask,
            PopulateTestDatabaseFromText,
            InitialiseDomainData, InitialiseApplicationData,
            TimeboxTemporalNormalisation, SessionTemporalNormalisation,
            UpdateTemporalModelService, CommitDB, PopulatePeriodRecords, SetCurrentTimePeriods, PopulateDateManagerDates,
            ResetTemporalNormalisationPeriodsAndMetrics, DatabaseRepairService, DatabasePatchService, DatabaseRecordDeletionService, RepairAllTemporalRecords, SetTimezoneOnAllRecords,

            # GUI use cases
            SetSelectedTask, SetSelectedDomain, SaveSashPosition, PersistWindowDimensionsAndPosition, SetSelectedAppLanguage, SetSelectedVaultLanguage,
            GenerateException, SetUiTheme, ToggleShowCompletedTasks, ShowCompletedTasksPublisher,
            ImportTextDialog,

            # GUI components
            DomainSelectionMenu,

            # Task use cases
            AddTask, SetTaskDomain, ChangeTaskParentId, RenameTask, ToggleAbsenceDetectionOnTask, UncompleteTask, MoveTaskUp, DeleteTask, PromoteTask,

            # Knowledgebase use cases
            AddKnowledgebaseFolder, UC_KB_SetSelectedKnowledgebaseFolder, SetKnowledgebaseFolderParentId, KnowledgebaseHierarchyChangedPublisher, CreateTestKnowledgebaseReferenceDocument,
            KnowledgebaseReferenceDocumentCreationService, DeleteKnowledgebaseFolder, AddKnowledgebaseWikiLink,
            MoveKnowledgebaseFolderUp, SimpleAddKnowledgebaseReferenceWikiLink, RenameKnowledgebaseFolder,
            KnowledgebaseSelectionChangedPublisher,
            KnowledgebaseDocumentCreationService, UC_KB_SetSelectedKnowledgebaseDocument,
            UC_KB_OpenSelectedDocument, KnowledgebaseDocumentService, RecentKnowledgebaseDocumentsChangedPublisher,
            KnowledgebaseFolderRepo, DocumentRepo, KnowledgebaseDocumentOwnershipRepo, TaskDocumentOwnershipRepo,
            UC_KB_OpenSpecifiedDocument,

            # Domain use cases
            AddDomain, DeleteDomain, ChangeDomainParentId, RenameDomain, RenameSelectedDomain, MoveDomainUp, DomainReset,
            SetDomainOnTaskHierarchy, DissolveDomain, SetDomainOnTaskHierarchyAndRemoveRoot, MergeDomain,
            ToggleDomainExplorerVisible,

            # Repositories
            RepoMediator, TaskRepo, AppStateRepo, TimeEntryRepo, TimeboxRepo,
            MetricsRepo, DailyTaskStatsRepo, PeriodRepo, DayBoundedTimeEntryRepo,
            DayBoundedTimeboxRepo, TimeboxDocumentRevertRepository, DomainRepo, HierarchyRepo,
            SessionRepo, AbsenceRepo, DayBoundedSessionRepo, DayBoundedAbsenceRepo, TimezoneRepo,

            # Use case facades
            PostFsmUseCases, UseCases,

            # Obsidian use cases
            CreateDocuments,

            CreateTaskWorkbookDocument,
            CreateTaskReferenceDocument,
            CreateTaskJournalDocument,

            TESTCreateDocumentsInSelectedTask,
            AddTaskWikiLink, SimpleAddTaskWikiLink, VaultPathService,
            ObsidianDocumentStateCaptureService, ObsidianDocumentCleanupService, AppendToFile,
            VaultDomainTransform, VaultTaskTransform, VaultKnowledgebaseTransform, VaultNodepathTransform,
            ObsidianTaskDocumentLaunchService, MarkdownDocumentCreationAndAppendService,
        ]:
            container.register(transient_class, scope=punq.Scope.transient)

        # --- Transient - build on the fly, stateless ---

        # --- manually constructed / configured singleton instances ---
        container.register(Environment, instance=env)
        container.register(EnvironmentPaths, instance=environment_paths)
        container.register(AppConfig, instance=app_config)
        container.register(LogConfig, instance=log_config)
        log_manager = container.resolve(LogManager) # to initialise early
        container.register(Clock, instance=clock)
        container.register(DbConnection, instance=container.resolve(SqlLite3Connection))
        container.resolve(UseCaseExecutor).set_container(container)
        container.register(
            WidgetFactory,
            instance=WidgetFactory(container)
        )

        event_bus = container.resolve(EventBus)
        scheduler = TemporalEventScheduler(clock=RealClock(), event_bus=event_bus, logger=logging.getLogger("test"))
        container.register(
            TemporalEventScheduler,
            instance=scheduler
        )
        scheduler.schedule(event=HeartbeatEvent(), interval_ms=1000)

        vault_path_service = container.resolve(VaultPathService)

        container.register(
            VaultFilesystemService,
            instance=VaultFilesystemService(
                vault_path_service.vault_fspath()
            )
        )

        container.register(
            TimeboxDocumentStateFilesystemService,
            instance=TimeboxDocumentStateFilesystemService(
                environment_paths.timebox_document_state_dir
            )
        )

        # Bootstrapping
        use_cases = container.resolve(UseCases)
        app_query = container.resolve(AppQuery)
        use_cases.bootstrap_domains()

        timezone_mgr = container.resolve(TimezoneMgr)
        timezone_mgr.set_configured_timezone_by_name(app_config.time_zone)

        # configure selected task id in TaskSelectionManager
        if app_query.get_domain_count() > 0:
            domain_id = container.resolve(AppStateRepo).get_selected_domain_id()
            if domain_id is None:
                domain_id = 1
                container.resolve(AppStateRepo).set_selected_domain_id(domain_id)
            selected_task_id = container.resolve(DomainRepo).get_selected_task(domain_id)
            if selected_task_id:
                nodepath = app_query.get_fully_qualified_nodepath(domain_id, selected_task_id)
                container.resolve(SelectionManager).set_selected_task(selected_task_id, domain_id, nodepath)

        return container

    @classmethod
    def configure_logging(cls, environment_paths: EnvironmentPaths):
        #log_dir = os.path.expanduser("~/.local/state/kworcs/logs")
        log_dir = environment_paths.log_dir
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, "kworcs.log")
        handler = TimedRotatingFileHandler(
            log_file,
            when="midnight",  # rotate day
            interval=1,
            backupCount=7  # keep 7 days
        )
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] [%(name)s] %(message)s")
        handler.setFormatter(formatter)
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        root_logger.addHandler(handler)

        # Silence noisy third-party libraries
        logging.getLogger("matplotlib.font_manager").setLevel(logging.WARNING)

        # also log to console
        console = logging.StreamHandler()
        console.setFormatter(formatter)
        root_logger.addHandler(console)

        logging.getLogger("transitions").setLevel(logging.WARNING)
        logging.getLogger("transitions.extensions.diagrams").setLevel(logging.WARNING)

    @classmethod
    def get_log_config(cls, env : Environment, environment_paths : EnvironmentPaths):
        #return LogConfig.from_yaml(environment_paths.log_config_path)
        match env:
            case Environment.TEST:
                return LogConfig.resolve_test_config()
            case Environment.DEV:
                return LogConfig.resolve_dev_config()
            case _:
                return LogConfig.resolve_installation_config(environment_paths)
