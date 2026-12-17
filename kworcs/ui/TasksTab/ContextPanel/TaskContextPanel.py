from dataclasses import dataclass
from tkinter import simpledialog, ttk

from kworcs.application.Events.TaskSelectionChanged import TaskSelectionChanged
from kworcs.application.formatting.DurationFormatter import DurationFormatter
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.events.AdminModeChanged import AdminModeChanged
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.interface_adapters.interface_adapters import (
    TASK_CTL__TaskContextPanel_HamburgerMenu__StartTask_01,
    TASK_CTL__TaskContextPanel_OperationsButton__StartTask_02,
    TASK_CTL__TaskContextPanel_DocumentsTab__OpenDocument_03
)
from kworcs.ui.lib.ContextPanel import ContextPanel
from kworcs.ui.lib.ContextSection import ContextSection


        
@dataclass
class TaskContextPanel(ContextPanel):
    show_documents_tab = True
    parent: ttk.Frame
    app_query: AppQuery
    use_cases: UseCases
    localizer: AppLocalizer

    TASK_CTL__TaskContextPanel_HamburgerMenu__StartTask_01: TASK_CTL__TaskContextPanel_HamburgerMenu__StartTask_01
    TASK_CTL__TaskContextPanel_OperationsButton__StartTask_02: TASK_CTL__TaskContextPanel_OperationsButton__StartTask_02
    TASK_CTL__TaskContextPanel_DocumentsTab__OpenDocument_03: TASK_CTL__TaskContextPanel_DocumentsTab__OpenDocument_03

    def __post_init__(self):
        super().__init__(parent=self.parent, localizer=self.localizer)
        self.task_id = None
        self.admin_mode = self.app_query.get_persisted_admin_mode()
        self._build_ui()
        self.build_menu()

    def handle_task_selection_changed(self, event: TaskSelectionChanged):
        print("TaskContextPanel::handle_task_selection_changed")
        if event.task_id is None: return
        self.load(event.task_id)

    def refresh_language(self):
        self.refresh_language()

    def apply_theme(self, theme_cols):
        self.apply_theme(theme_cols)

    def build_menu(self):
        self.clear_menu()
        self.menu.add_command(
            label=self._get_text("tabs.workspace.context.rename"),
            command=self._on_rename
        )
        self.menu.add_command(
            label=self._get_text("tabs.workspace.context.open_document"),
            command=self._on_open_document
        )
        self.menu.add_command(
            label=self._get_text("tabs.workspace.context.create_subtask"),
            command=self._on_create_subtask
        )
        self.menu.add_separator()

        self.menu.add_command(
            label=self._get_text("tabs.workspace.context.start_timebox"),
            command=self.TASK_CTL__TaskContextPanel_HamburgerMenu__StartTask_01.controller
        )
        self.menu.add_command(
            label=self._get_text("tabs.workspace.context.end_timebox"),
            command=self._on_end_task_timebox
        )
        self.menu.add_command(
            label=self._get_text("tabs.workspace.context.complete_task"),
            command=self._on_complete
        )
        self.menu.add_separator()

    
    # def _on_start_timebox_hamburger_menu_item_clicked(self):
    #     self.load(self.task_id)
    #     self.ctl_task_context_panel_hamburger_menu__start_task.execute()

    def _build_ui(self):
        # --------------------------------------------------------------
        # Properties tab
        # --------------------------------------------------------------

        self.properties_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.properties_tab, text=self._get_text("tabs.workspace.context.properties"))
        self.properties_tab.grid_columnconfigure(index=0, weight=1)
        self.properties_tab.grid_rowconfigure(index=0, weight=1)

        self.properties_section = ContextSection(self.properties_tab)
        self.properties_section.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        self.total_time_value, self.total_time_row = self.properties_section.add_property(
            self._get_text("tabs.workspace.context.total_time")
        )
        self.timebox_count_value, self.timebox_count_row = self.properties_section.add_property(
            self._get_text("tabs.workspace.context.timebox_count")
        )
        self.task_id_value, self.task_id_row = self.properties_section.add_property("task id")
        self.parent_id_value, self.parent_id_row = self.properties_section.add_property("parent id")
        self.domain_id_value, self.projection_id_row = self.properties_section.add_property("projection id")

        # self.task_id_value = (
        #     self.properties_section.add_property("task id")
        # )
        #
        # self.parent_id_value = (
        #     self.properties_section.add_property("parent id")
        # )
        #
        # self.projection_id_value = (
        #     self.properties_section.add_property("projection id")
        # )

        # --------------------------------------------------------------
        # Operations
        # --------------------------------------------------------------

        self.operations_section = ContextSection(self)

        self.operations_section.grid(row=2, column=0, sticky="ew", padx=8, pady=4)

        self.start_timebox_button = self.operations_section.add_button(
            self._get_text("tabs.workspace.context.start_timebox"),
            #self._on_start_timebox_button_pressed
            self.TASK_CTL__TaskContextPanel_OperationsButton__StartTask_02.controller
        )

        self.end_timebox_button = self.operations_section.add_button(
            self._get_text("tabs.workspace.context.end_timebox"),
            self._on_end_task_timebox
        )

        self._update_admin_properties_visibility()

    def load(self, task_id: int):

        if task_id is None: return

        self.task_id = task_id
        task_context = self.app_query.get_task_context(task_id)
        self.set_title(task_context.name)
        self.total_time_value.configure(
            text=DurationFormatter.format_seconds(task_context.total_time_ms)
        )
        self.timebox_count_value.configure(
            text=str(task_context.timebox_count)
        )
        self.task_id_value.configure(text=task_context.id)
        self.parent_id_value.configure(text=task_context.parent_id)
        self.domain_id_value.configure(text=task_context.domain_id)
        self._update_operations(task_context)
        self._update_menu(task_context)

    def _update_menu(self, task):
        self.build_menu()
        self.menu.add_command(label=self._get_text("tabs.workspace.context.rename"), command=self._on_rename)
        self.menu.add_command(label=self._get_text("tabs.workspace.context.open_document"), command=self._on_open_document)
        self.menu.add_separator()
        absence_label = (
            "tabs.workspace.context.disable_absence_detection"
            if task.absence_detection_enabled else "tabs.workspace.context.enable_absence_detection"
        )
        self.menu.add_command(label=self._get_text(absence_label), command=self._on_toggle_absence_detection)

    def _update_admin_properties_visibility(self):
        rows = (
            self.task_id_row,
            self.parent_id_row,
            self.projection_id_row,
        )

        if self.admin_mode:
            for row in rows: row.grid()
        else:
            for row in rows: row.grid_remove()

    # ------------------------------------------------------------------
    # Operations state
    # ------------------------------------------------------------------

    def _update_operations(self, task):

        if task.is_running:
            self.start_timebox_button.configure(state="disabled")
            self.end_timebox_button.configure(state="normal")
        else:
            self.start_timebox_button.configure(state="normal")
            self.end_timebox_button.configure(state="disabled")

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------


    # def _on_start_timebox_button_pressed(self):
    #     self.ctl_task_context_panel_operations_button__start_task.execute()
    #     self.load(self.task_id)

    def _on_end_task_timebox(self):
        self.use_cases.fsm_dispatch_end_timebox()
        self.load(self.task_id)

    def _on_complete(self):
        if self.task_id is not None:
            self.use_cases.complete_selected_task()

    def _on_open_document(self):
        domain_id = self.app_query.get_task_domain_id(self.task_id)
        self.TASK_CTL__TaskContextPanel_DocumentsTab__OpenDocument_03.execute(
            domain_id,
            self.task_id,
            create_if_not_exit=True
        )

        # if self.task_id is not None:
        #     domain_id = self.app_query.get_task_domain_id(self.task_id)
        #     self.use_cases.open_task_document(domain_id, self.task_id, create_if_not_exit=True)

    def _on_create_subtask(self):
        if self.task_id is not None:
            name = simpledialog.askstring(
                self.localizer.t("tabs.tasks.display_panel.dialog.add_task.title"),
                self.localizer.t("tabs.tasks.display_panel.dialog.add_task.prompt"),
            )
            if not name: return
            self.use_cases.add_task(
                name,
                self.task_id,
                self.app_query.get_selected_domain_id()
            )

    def _on_rename(self):
        # Get the current task name to pre-fill the dialog
        current_name = self.app_query.get_task_name(self.task_id)
        # Ask user with pre-filled name
        new_name = simpledialog.askstring(
            self.localizer.t("tabs.tasks.display_panel.dialog.rename_node.title"),
            self.localizer.t("tabs.tasks.display_panel.dialog.rename_node.prompt"),
            initialvalue=current_name  # <-- pre-fills the text box
        )
        if new_name and self.task_id is not None:
            self.use_cases.rename_task(self.task_id, new_name)

    def _on_set_projection(self):
        if self.task_id is not None:
            self.use_cases.set_selected_domain(self.task_id)

    def _on_move_up(self):
        if self.task_id is not None:
            self.use_cases.move_task_up(self.task_id)

    def _on_toggle_absence_detection(self):
        if self.task_id is not None:
            self.use_cases.toggle_enable_absence_detection_on_task(self.task_id)
            self.load(self.task_id)

    def _get_text(self, key: str) -> str:
        return self.localizer.t(key)

    def handle_admin_mode_changed(self, event: AdminModeChanged):
        print("TaskContextView::handle_admin_mode_changed")
        self.admin_mode = event.admin_mode
        self._update_admin_properties_visibility()
