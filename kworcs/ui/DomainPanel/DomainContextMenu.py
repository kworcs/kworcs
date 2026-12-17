import tkinter as tk
from tkinter import ttk
from tkinter import simpledialog

from kworcs.application.dto.ChartThemeColours import ChartThemeColours
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.fsm.TaskManagerFSMDispatcher import TaskManagerFSMDispatcher
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.ui.DomainPanel.DomainSelectionMenu import DomainSelectionMenu


class DomainContextMenu:
    def __init__(
            self,
            tree: ttk.Treeview,
            app_query: AppQuery,
            use_cases: UseCases,
            localizer: AppLocalizer,
            fsm_dispatcher: TaskManagerFSMDispatcher,
            projection_repo: DomainRepo,
            domain_selection_menu: DomainSelectionMenu
    ):
        self.tree = tree
        self.app_query = app_query
        self.use_cases = use_cases
        self.localizer = localizer
        self.fsm_dispatcher = fsm_dispatcher
        self.projection_repo = projection_repo
        self.domain_selection_menu = domain_selection_menu

        self.theme_cols = None
        self._popup = None
        self._selected_task_id = None

    # ------------------------------------------------------------------
    # Colours
    # ------------------------------------------------------------------
    def apply_theme(self, theme_cols: ChartThemeColours):
        self.theme_cols = theme_cols

    def show(self, event):
        tree = self.tree
        iid = tree.identify_row(event.y)
        if not iid:
            self._add_root_projection()
            return
        self._prepare_selection(iid)
        selected_ids = self._get_selected_tasks()
        self._popup = self._build_menu(selected_ids)
        self._popup.configure(
            background=self.theme_cols.background,
            foreground=self.theme_cols.foreground,
        )
        self._popup.tk_popup(event.x_root, event.y_root)

    def _prepare_selection(self, iid):
        if iid not in self.tree.selection():
            self.tree.selection_set(iid)
        self.tree.focus(iid)
        self._selected_task_id = int(iid)

    def _get_selected_tasks(self):
        return [int(iid) for iid in self.tree.selection()]

    # create sub folder
    # rename
    # delete
    # close all tasks in folder
    def _build_menu(self, selected_ids):
        menu = tk.Menu(self.tree, tearoff=0)
        count = len(selected_ids)

        if count == 1:
            selected_id = selected_ids[0]

            menu.add_command(
                label=self.localizer.t("tabs.workspace.projection_panel.context_menu.create_sub_folder"),
                command=lambda: self._add_sub_folder()
            )

            menu.add_command(
                label=self.localizer.t("tabs.workspace.projection_panel.context_menu.rename"),
                command=lambda: self._rename_projection_node(selected_id)
            )

            # menu.add_command(
            #     label=self.localizer.t("tabs.workspace.projection_panel.context_menu.delete"),
            #     command=lambda: self._delete_projection_node(selected_id)
            # )

            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.move_up"),
                command=lambda: self._move_node_up(selected_id)
            )

            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.dissolve_domain"),
                command=lambda: self._dissolve_domain(selected_id)
            )

            self._add_domain_menu(menu, selected_id)

        return menu

    def _add_domain_menu(self, menu, selected_id):

        menu.add_separator()

        domain_menu = self.domain_selection_menu.create(
            parent_menu=menu,
            on_domain_selected=lambda domain_id:
            self._set_domain(
                selected_id,
                domain_id,
            )
        )

        menu.add_cascade(
            label="Merge Domain →",
            menu=domain_menu,
        )

    def _rename_projection_node(self, task_id):
        current_name = self.app_query.get_task_name(task_id)
        new_name = simpledialog.askstring(
            self.localizer.t( "tabs.workspace.projection_panel.dialog.rename_node.title" ),
            self.localizer.t( "tabs.workspace.projection_panel.dialog.rename_node.prompt" ),
            initialvalue=current_name,
        )
        if new_name: self.use_cases.rename_domain(task_id, new_name)

    def _add_sub_folder(self):
        name = simpledialog.askstring(
            self.localizer.t( "tabs.tasks.display_panel.dialog.add_task.title" ),
            self.localizer.t( "tabs.tasks.display_panel.dialog.add_task.prompt" ),
        )

        if not name: return
        domain_id = self.app_query.get_persisted_selected_domain_id()
        self.use_cases.add_domain(domain_id, name)

    def _add_root_projection(self):
        name = simpledialog.askstring(
            self.localizer.t("tabs.tasks.display_panel.dialog.add_projection.title"),
            self.localizer.t("tabs.tasks.display_panel.dialog.add_projection.prompt")
        )
        if not name:
            return

        self.use_cases.add_domain(None, name)

    # deletion only possible if
    # no sub projections
    # no associated tasks
    # otherwise error message and bail
    # def _delete_projection_node(self, domain_id):
    #     has_sub_projections = self.app_query.has_sub_projections(domain_id)
    #     has_associated_tasks = self.app_query.has_associated_tasks(domain_id)
    #     if has_sub_projections or has_associated_tasks:
    #         # messagebox: delete not possible
    #         msg = ""
    #         if has_sub_projections: msg += f"has_sub_projections: {has_sub_projections}"
    #         if has_associated_tasks: msg += f"has_associated_tasks {has_associated_tasks}"
    #         messagebox.showerror(
    #             "Cannot delete",
    #             msg
    #         )
    #         return
    #     self.use_cases.delete_projection(domain_id)

    def _move_node_up(self, selected_id):
        if selected_id is None:
            return
        self.use_cases.move_domain_up(selected_id)

    def _dissolve_domain(self, selected_id):
        if selected_id is None:
            return
        self.use_cases.dissolve_domain(selected_id)

    def _set_domain(self, selected_ids, domain_id):
        self.use_cases.merge_domain(selected_ids, domain_id)