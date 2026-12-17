from typing import ClassVar
from dataclasses import dataclass
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.DbConnection import DbConnection
from kworcs.infrastructure.database.repositories.Repository import Repository
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodIds


@dataclass#(frozen=True)
class AppStateRepo(Repository):
    db_connection: DbConnection
    clock: Clock
    table_name: ClassVar[str] = "app_state"

    # -----------------------------------------------------------------------------------------------------------------
    # GETTERS
    # -----------------------------------------------------------------------------------------------------------------

    def get_absence_detection_service_active(self):
        return self.get_kvp_bool('absence_detection_service_active')

    def get_obsidian_service_active(self):
        return self.get_flag("obsidian_service_active")

    def get_admin_mode(self):
        return self.get_flag("admin_tab_visible")

    def get_domain_explorer_visible_state(self):
        return self.get_flag("domain_explorer_visible")

    # def get_show_completed_tasks_state(self):
    #     return self.get_flag("show_completed_tasks")

    def get_system_notification_service_active(self):
        return self.get_flag('system_notification_service_active')

    def get_window_dimensions_and_position(self):
        window_size_width = self.get_kvp_int('window_size_width')
        window_size_height = self.get_kvp_int('window_size_height')
        window_x_pos = self.get_kvp_int('window_x_pos')
        window_y_pos = self.get_kvp_int('window_y_pos')
        if window_size_width is None: window_size_width = 800
        if window_size_height is None: window_size_height = 600
        if window_x_pos is None: window_x_pos = 200
        if window_y_pos is None: window_y_pos = 200
        return (int(window_size_width), int(window_size_height), int(window_x_pos), int(window_y_pos))

    # def get_selected_task(self):
    #     return self.get_kvp_int('selected_task_id')

    def get_selected_domain_id(self):
        return self.get_kvp_int('selected_projection_id')

    def get_active_timebox_id(self):
        return self.get_kvp_int('timebox_id')

    def get_active_time_entry_id(self):
        return self.get_kvp_int('time_entry_id')

    def get_metrics_processed_checkpoint(self):
        return self.get_kvp_int("checkpoint_duration_accumilated")

    def get_checkpoint_temporal_normalisation_processed(self):
        return self.get_kvp_int("checkpoint_temporal_normalisation_processed")

    def get_current_day_id(self):
        return self.get_kvp_int("current_day_id")

    def get_current_week_id(self):
        return self.get_kvp_int("current_week_id")

    def get_current_month_id(self):
        return self.get_kvp_int("current_month_id")

    def get_current_quarter_id(self):
        return self.get_kvp_int("current_quarter_id")

    def get_current_year_id(self):
        return self.get_kvp_int("current_year_id")

    def get_current_period_id(self, period: str):
        return self.get_kvp_int(f"current_{period}_id")

    def get_checkpoint_temporal_normalisation_session_processed(self):
        return self.get_kvp_int("checkpoint_temporal_normalisation_session_processed")

    def get_selected_knowledgebase_folder_id(self):
        return self.get_kvp_int("selected_knowledgebase_folder_id")

    def get_previously_selected_knowledgebase_folder_id(self):
        return self.get_kvp_int("previously_selected_knowledgebase_folder_id")

    # -----------------------------------------------------------------------------------------------------------------
    # SETTERS
    # -----------------------------------------------------------------------------------------------------------------

    def set_selected_knowledgebase_folder_id(self, selected_knowledgebase_folder_id):
        self.set_kvp_int('selected_knowledgebase_folder_id', selected_knowledgebase_folder_id)

    def set_previously_selected_knowledgebase_folder_id(self, previously_selected_knowledgebase_folder_id):
        self.set_kvp_int('previously_selected_knowledgebase_folder_id', previously_selected_knowledgebase_folder_id)

    def set_absence_detection_service_active(self, absence_detection_service_active):
        self.set_flag('absence_detection_service_active', absence_detection_service_active)

    def set_obsidian_service_active(self, obsidian_service_active):
        self.set_flag("obsidian_service_active", obsidian_service_active)

    def set_system_notification_service_active(self, system_notification_service_active):
        self.set_flag('system_notification_service_active', system_notification_service_active)

    def set_window_dimensions_and_position(self, width, height, window_x_pos, window_y_pos):
        self.set_kvp('window_size_width', width)
        self.set_kvp('window_size_height', height)
        self.set_kvp('window_x_pos', window_x_pos)
        self.set_kvp('window_y_pos', window_y_pos)

    def set_selected_task_id(self, selected_task_id : int):
        self.set_kvp_int('selected_task_id', selected_task_id)

    def set_previously_selected_task_id(self, selected_task_id):
        self.set_kvp_int('previously_selected_task_id', selected_task_id)

    def set_selected_domain_id(self, domain_id):
        self.set_kvp_int('selected_projection_id', domain_id)

    def set_metrics_processed_checkpoint(self, timebox_id: int):
        self.set_kvp_int("checkpoint_duration_accumilated", timebox_id)

    def set_checkpoint_timebox_temporal_normalisation_processed(self, timebox_id):
        self.set_kvp_int("checkpoint_temporal_normalisation_processed", timebox_id)

    def set_checkpoint_temporal_normalisation_session_processed(self, checkpoint_session_id):
        self.set_kvp_int("checkpoint_temporal_normalisation_session_processed", checkpoint_session_id)

    def set_current_period_ids(self, period_ids : PeriodIds):
        self.set_kvp_int("current_day_id", period_ids.day_id)
        self.set_kvp_int("current_week_id", period_ids.week_id)
        self.set_kvp_int("current_month_id", period_ids.month_id)
        self.set_kvp_int("current_quarter_id", period_ids.quarter_id)
        self.set_kvp_int("current_year_id", period_ids.year_id)

    def get_ui_theme(self) -> str:
        return self.get_kvp("ui_theme")

    def set_ui_theme(self, theme: str) -> str:
        return self.set_kvp("ui_theme", theme)

    def set_admin_mode(self, admin_tab_visible_state : bool):
        return self.set_flag("admin_tab_visible", admin_tab_visible_state)

    def set_domain_explorer_visible(self, is_visible):
        self.set_flag(key="domain_explorer_visible", value=is_visible)

    def get_domain_explorer_visible(self):
        return self.get_flag(key="domain_explorer_visible")

