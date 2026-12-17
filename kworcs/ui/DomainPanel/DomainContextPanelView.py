from tkinter import simpledialog

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases

from kworcs.ui.lib.ContextPanel import ContextPanel
from kworcs.ui.lib.ContextSection import ContextSection


class DomainContextPanel(ContextPanel):

    def __init__(
        self,
        parent,
        app_query: AppQuery,
        use_cases: UseCases,
        localizer: AppLocalizer,
    ):
        super().__init__(parent=parent, localizer=localizer)
        self.app_query = app_query
        self.use_cases = use_cases
        self.projection_id = None
        self._build_ui()
        self.build_menu()

    def build_menu(self, projection=None):
        self.clear_menu()
        self.menu.add_command(label=self._get_text("tabs.workspace.context.new_folder"), command=self._on_new_folder)
        self.menu.add_command(label=self._get_text("tabs.workspace.context.rename"), command=self._on_rename)
        self.menu.add_command(label=self._get_text("tabs.workspace.context.move_up"), command=self._on_move_up)
        # self.menu.add_separator()
        delete_state = "normal"
        if projection is not None and projection.is_root: delete_state = "disabled"
        #self.menu.add_command(label=self._get_text("tabs.workspace.context.delete"), command=self._on_delete, state=delete_state)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------
    def _build_ui(self):

        # --------------------------------------------------------------
        # Properties tab
        # --------------------------------------------------------------

        self.properties_section = ContextSection(
            self.properties_tab
        )

        self.properties_section.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=4,
            pady=4
        )

        self.open_count_value = (
            self.properties_section.add_property(
                self._get_text(
                    "tabs.workspace.context.open_tasks"
                )
            )
        )

        self.closed_count_value = (
            self.properties_section.add_property(
                self._get_text(
                    "tabs.workspace.context.closed_tasks"
                )
            )
        )

        self.total_count_value = (
            self.properties_section.add_property(
                self._get_text(
                    "tabs.workspace.context.total_tasks"
                )
            )
        )

        # --------------------------------------------------------------
        # Operations
        # --------------------------------------------------------------

        self.operations_section = ContextSection(
            self
        )

        self.operations_section.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=8,
            pady=4
        )

        # self.operations_section.grid(
        #     row=3,
        #     column=0,
        #     sticky="ew",
        #     padx=8,
        #     pady=4
        # )

        self.new_folder_button = (
            self.operations_section.add_button(
                self._get_text(
                    "tabs.workspace.context.new_folder"
                ),
                self._on_new_folder
            )
        )

        self.rename_button = (
            self.operations_section.add_button(
                self._get_text(
                    "tabs.workspace.context.rename"
                ),
                self._on_rename
            )
        )

        self.move_up_button = (
            self.operations_section.add_button(
                self._get_text(
                    "tabs.workspace.context.move_up"
                ),
                self._on_move_up
            )
        )

    # ------------------------------------------------------------------
    # Load
    # ------------------------------------------------------------------
    def load(self, projection_id: int):
        self.projection_id = projection_id

        projection = self.app_query.get_domain_context(
            projection_id
        )

        self.set_title(
            projection.name
        )

        self._update_properties(projection)
        self._update_operations(projection)
        self.build_menu(projection)

    def _update_properties(self, projection):
        self.open_count_value.configure(text=str(projection.open_task_count))
        self.closed_count_value.configure(text=str(projection.closed_task_count))
        self.total_count_value.configure(text=str(projection.task_count))

    def _update_operations(self, projection):
        if projection.is_root:
            #self.delete_button.configure(state="disabled")
            self.move_up_button.configure(state="disabled")
        else:
            #self.delete_button.configure(state="normal")
            self.move_up_button.configure(state="normal")

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    def _on_new_folder(self):
        if self.projection_id is not None:
            new_name = simpledialog.askstring(
                self.localizer.t("tabs.workspace.projection_panel.dialog.new_folder.title"),
                self.localizer.t("tabs.workspace.projection_panel.dialog.new_folder.prompt"),
            )
            if new_name:
                self.use_cases.add_domain(self.projection_id, new_name)

    def _on_rename(self):
        if self.projection_id is not None:
            current_name = self.app_query.get_domain_name(self.projection_id)
            new_name = simpledialog.askstring(
                self.localizer.t("tabs.workspace.projection_panel.dialog.rename_node.title"),
                self.localizer.t("tabs.workspace.projection_panel.dialog.rename_node.prompt"),
                initialvalue=current_name,
            )
            if new_name:
                self.use_cases.rename_domain(self.projection_id, new_name)

    def _on_move_up(self):
        if self.projection_id is not None:
            self.use_cases.move_domain_up(self.projection_id)

    # def _on_delete(self):
    #     if self.projection_id is not None:
    #         self.use_cases.delete_projection(self.projection_id)

    # ------------------------------------------------------------------
    # Language / theme
    # ------------------------------------------------------------------

    def refresh_language(self):
        pass

    def apply_theme(self, theme_cols):
        pass

    def _get_text(self, key: str) -> str:
        return self.localizer.t(key)