from kworcs.application.Events.AppDimensionsChanged import AppDimensionsChanged
from kworcs.application.Events.AppEnded import AppEnded
from kworcs.application.Events.AppStarted import AppStarted
from kworcs.application.Events.DatePeriodsUpdated import DatePeriodsUpdated
from kworcs.application.Events.ErrorEvent import ErrorEvent
from kworcs.application.Events.FSMStateChanged import FSMStateChanged
from kworcs.application.Events.KnowledgebaseHierarchyChanged import KnowledgebaseHierarchyChanged
from kworcs.application.Events.KnowledgebaseFolderSelectionChanged import KnowledgebaseFolderSelectionChanged
from kworcs.application.Events.LanguageChanged import LanguageChanged
from kworcs.application.Events.ObsidianRestartRequired import ObsidianRestartRequired
from kworcs.application.Events.DomainSelectionChanged import DomainSelectionChanged
from kworcs.application.Events.DomainHierarchyChanged import DomainHierarchyChanged
from kworcs.application.Events.PresenceDetected import PresenceDetected
from kworcs.application.Events.PresenceLost import PresenceLost
from kworcs.application.Events.RecentKnowledgebaseDocumentsChanged import RecentKnowledgebaseDocumentsChanged
from kworcs.application.Events.RecentTasksChanged import RecentTasksChanged
from kworcs.application.Events.TaskSelectionChanged import TaskSelectionChanged
from kworcs.application.Events.TaskHierarchyChanged import TaskHierarchyChanged
from kworcs.application.Events.ObsidianNotInstalled import ObsidianNotInstalled
from kworcs.application.Events.ObsidianVaultNotConfigured import ObsidianVaultNotConfigured
from kworcs.domain.event_publishers.TextImportedToNewRootEventPublisher import TextImportedToNewRootEventPublisher
from kworcs.domain.event_publishers.TextImportedToSelectedTaskEventPublisher import \
    TextImportedToSelectedTaskEventPublisher
from kworcs.domain.events.AdminModeChanged import AdminModeChanged
from kworcs.domain.events.DomainExplorerVisibleChanged import DomainExplorerVisibleChanged
from kworcs.domain.events.HeartbeatEvent import HeartbeatEvent
from kworcs.domain.events.ShowCompletedTasksChanged import ShowCompletedTasksChanged
from kworcs.domain.events.TextImportedToNewRoot import TextImportedToNewRoot
from kworcs.domain.events.TextImportedToSelectedTask import TextImportedToSelectedTask
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.fsm.FsmEvents import StartSelectedTaskRequested, CompleteCurrentAndStartSelectedTaskRequested, \
    EndTaskTimeboxRequested, CompleteCurrentTaskRequested, AbsentRequested, ResumeFromAbsentRequested
from kworcs.domain.fsm.TaskManagerFSMDispatcher import TaskManagerFSMDispatcher
from kworcs.domain.stateful_services.AbsenceDetectionService import AbsenceDetectionService
from kworcs.domain.use_case_facades.PostFsmUseCases import PostFsmUseCases
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.ui.GuiRoot import GuiRoot


class EventRegistry:

    @staticmethod
    def register_gui_events(event_bus: EventBus, gui_root : GuiRoot):
        subscriptions = {

            #########
            # DOMAIN
            #########
            DomainSelectionChanged: [
                gui_root.work_tab.planning_tab.tasks_panel.handle_domain_selection_changed,
                gui_root.work_tab.status_panel.handle_domain_selection_changed
            ],
            DomainHierarchyChanged: gui_root.work_tab.domain_panel.handle_domain_hierarchy_changed,

            #######
            # TASK
            #######
            TaskSelectionChanged: [
                #gui_root.planning_tab.tasks_panel.handle_task_selection_changed, # why should task components handle their own task selection event? Task selection can only originate in the gui, and so the selection has already been madein the task tab, there is nothing for the task tab to do. perhaps other components want to handle the event, like status_panel, and context panel, but not the tasks panel iself.
                gui_root.work_tab.planning_tab.task_context_panel.handle_task_selection_changed,
                gui_root.work_tab.status_panel.handle_task_selection_changed
            ],
            TaskHierarchyChanged: gui_root.work_tab.planning_tab.tasks_panel.handle_task_hierarchy_changed,
            ShowCompletedTasksChanged: gui_root.work_tab.planning_tab.handle_show_completed_tasks_changed,
            TextImportedToSelectedTask: gui_root.app_menu.handle_text_imported_to_selected_task,
            TextImportedToNewRoot: gui_root.app_menu.handle_text_imported_to_new_root,

            ################
            # KNOWLEDGEBASE
            ################
            KnowledgebaseFolderSelectionChanged: [
                gui_root.knowledge_tab.knowledgebase_context_panel.handle_knowledgebase_selection_changed
            ],
            KnowledgebaseHierarchyChanged: [
                gui_root.knowledge_tab.knowledgebase_tree_panel.handle_knowledgebase_hierarchy_changed
            ],

            #########
            # DOMAIN
            #########
            FSMStateChanged: gui_root.work_tab.status_panel.handle_fsm_state_changed,
            DatePeriodsUpdated: [
                gui_root.work_tab.reports_tab.timesheet_tab.period_selector.handle_date_periods_updated,
                gui_root.work_tab.charts_tab.pie_charts_tab.period_selector.handle_date_periods_updated,
                gui_root.work_tab.charts_tab.line_plot_tab.period_selector.handle_date_periods_updated,
                gui_root.work_tab.charts_tab.bar_chart_tab.period_selector.handle_date_periods_updated
            ],
            DomainExplorerVisibleChanged: gui_root.work_tab.handle_on_domain_explorer_visible_changed,

            ##############
            # APPLICATION
            ##############
            AdminModeChanged: [
                gui_root.app_menu.handle_admin_mode_changed,
                gui_root.work_tab.planning_tab.task_context_panel.handle_admin_mode_changed,
                gui_root.handle_admin_tab_visibility_change
            ],
            LanguageChanged: gui_root.handle_language_changed,
            RecentTasksChanged: gui_root.app_menu.handle_recent_tasks_changed,
            RecentKnowledgebaseDocumentsChanged: gui_root.app_menu.handle_recent_kb_docs_changed,
            ObsidianNotInstalled: gui_root.handle_obsidian_not_installed,
            ObsidianVaultNotConfigured: gui_root.handle_obsidian_vault_not_configured,
            ObsidianRestartRequired: gui_root.handle_obsidian_restart_required,
            AppDimensionsChanged: gui_root.handle_app_dimensions_changed,
            ErrorEvent: gui_root.handle_error_event,
            ThemeChanged: [
                gui_root.handle_theme_changed,
                gui_root.app_menu.handle_theme_changed,
                gui_root.work_tab.handle_theme_changed,
                #gui_root.work_tab.planning_tab.tasks_panel.handle_theme_changed,
                gui_root.work_tab.charts_tab.pie_charts_tab.handle_theme_changed,
                gui_root.work_tab.charts_tab.line_plot_tab.handle_theme_changed,
                gui_root.work_tab.charts_tab.bar_chart_tab.handle_theme_changed,
                gui_root.knowledge_tab.handle_theme_changed,
                #gui_root.knowledge_tab.knowledgebase_tree_panel.handle_theme_changed,
            ],
            AppEnded: gui_root.handle_app_ended
        }
        for event_type, handlers in subscriptions.items():
            event_bus.subscribe(event_type, handlers)

    @staticmethod
    def register_absence_detection_event(
            fsm_dispatcher: TaskManagerFSMDispatcher,
            event_bus,
            ui_dispatcher,
            app_session,
            absence_detection_service : AbsenceDetectionService
    ):

        event_bus.subscribe(
            PresenceLost,
            fsm_dispatcher.handle_presence_lost,
            dispatcher=ui_dispatcher
        )

        event_bus.subscribe(
            PresenceDetected,
            fsm_dispatcher.handle_presence_detected,
            dispatcher=ui_dispatcher
        )

        event_bus.subscribe(
            PresenceLost,
            app_session.handle_presence_lost,
            dispatcher=ui_dispatcher
        )

        event_bus.subscribe(
            PresenceDetected,
            app_session.handle_presence_detected,
            dispatcher=ui_dispatcher
        )

        event_bus.subscribe(
            AppStarted,
            app_session.handle_app_started,
            dispatcher=ui_dispatcher
        )

        event_bus.subscribe(
            AppEnded,
            absence_detection_service.handle_app_ended
        )

        event_bus.subscribe(
            AppStarted,
            absence_detection_service.handle_app_started,
        )

        event_bus.subscribe(
            AppEnded,
            app_session.handle_app_ended
        )


    @staticmethod
    def register_fsm_events(event_bus : EventBus, post_fsm_use_cases : PostFsmUseCases):
        subscriptions = {
            StartSelectedTaskRequested: post_fsm_use_cases.handle_start_selected_timebox_requested,
            CompleteCurrentAndStartSelectedTaskRequested: post_fsm_use_cases.handle_end_current_and_start_selected_timebox_requested,
            EndTaskTimeboxRequested: post_fsm_use_cases.handle_end_timebox_requested,
            CompleteCurrentTaskRequested: post_fsm_use_cases.handle_complete_current_task_requested,
            AbsentRequested: post_fsm_use_cases.handle_absent_requested,
            ResumeFromAbsentRequested: post_fsm_use_cases.handle_resume_from_absent_requested
        }

        for event_type, handlers in subscriptions.items():
            event_bus.subscribe(event_type, handlers)

    @classmethod
    def register_heart_beat_event_handler(cls, event_bus, temporal_event_handler, app_session, ui_dispatcher):
        event_bus.subscribe(
            HeartbeatEvent,
            temporal_event_handler.on_set_active_timebox_last_seen_pulse,
            dispatcher=temporal_event_handler.dispatcher
        )

        event_bus.subscribe(
            HeartbeatEvent,
            app_session.handle_heartbeat_event,
            dispatcher=temporal_event_handler.dispatcher
        )

