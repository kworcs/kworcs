import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from tkinter import simpledialog

from kworcs.application.dto.ChartThemeColours import ChartThemeColours
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.interface_adapters.interface_adapters import \
    TASK_CTL__TreePanel_ContextMenu__StartTask_05
from kworcs.ui.DomainPanel.DomainSelectionMenu import DomainSelectionMenu

@dataclass
class TreeContextMenu:
    tree: ttk.Treeview
    app_query: AppQuery
    use_cases: UseCases
    localizer: AppLocalizer
    domain_selection_menu: DomainSelectionMenu
    ctl_task_treepanel_contextmenu_starttask: TASK_CTL__TreePanel_ContextMenu__StartTask_05

    def __post_init__(self):
        # self.tree = tree
        # self.app_query = app_query
        # self.use_cases = use_cases
        # self.localizer = localizer
        # self.domain_selection_menu = domain_selection_menu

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
            self._add_root_level_task()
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

    def _build_menu(self, selected_ids):
        menu = tk.Menu(self.tree, tearoff=0)
        count = len(selected_ids)

        # MULTI SELECTION COMMANDS
        if count >= 1:
            projection_id = self.app_query.get_task_domain_id(selected_ids[0])

            menu.add_command(
                label=self.localizer.t(
                    "tabs.tasks.display_panel.context_menu.toggle_absence_detection",
                    absence_detection_enabled_on_task=self.app_query.get_absence_detection_enabled_on_task(selected_ids[0])
                ),
                command=lambda: self.use_cases.toggle_enable_absence_detection_on_task(selected_ids)
            )

            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.move_up"),
                command=lambda: self.use_cases.move_task_up(selected_ids)
            )

            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.delete"),
                command=lambda: self._delete_task(projection_id, selected_ids)
            )

            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.promote_task"),
                command=lambda: self.use_cases.promote_task(projection_id, selected_ids)
            )

        # SINGLE SELECTION COMMANDS
        if count == 1:
            selected_id = selected_ids[0]
            projection_id = self.app_query.get_task_domain_id(selected_id)
            task_id = int(selected_id) # self.app_query.get_selected_task(projection_id)

            menu.add_command(
                label=self.localizer.t("tabs.tasks.display_panel.context_menu.rename"),
                command=lambda: self._rename_node(selected_id)
            )

            # menu.add_command(
            #     label=self.localizer.t("tabs.tasks.display_panel.context_menu.open_document"),
            #     command=lambda:  self.use_cases.open_task_document(projection_id, selected_id)
            # )

            # workbook
            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.open_workbook_document"),
                command = lambda: self.use_cases.open_task_workbook_document(projection_id, selected_id)
            )

            # reference
            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.open_reference_document"),
                command=lambda:  self.use_cases.open_task_reference_document(projection_id, selected_id)
            )

            # journal
            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.open_journal_document"),
                command=lambda:  self.use_cases.open_task_journal_document(projection_id, selected_id)
            )

            menu.add_command(
                label=self.localizer.t("tabs.tasks.display_panel.context_menu.create_sub_task"),
                command=self._add_sub_task
            )

            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.add_root_level_task"),
                command=self._add_root_level_task
            )

            menu.add_separator()

            menu.add_command(
                label=self.localizer.t( "tabs.tasks.display_panel.context_menu.start_selected_task" ),
                command= self.ctl_task_treepanel_contextmenu_starttask.controller
            )

            menu.add_command(
                label=self.localizer.t( "tabs.tasks.display_panel.context_menu.complete_selected_task" ),
                command=self.use_cases.complete_selected_task
            )

        self._add_domain_menu(menu, selected_ids)

        return menu

    def _add_domain_menu(self, menu, selected_ids):

        menu.add_separator()

        domain_menu = self.domain_selection_menu.create(
            parent_menu=menu,
            on_domain_selected=lambda domain_id:
            self._set_domain(
                selected_ids,
                domain_id,
            )
        )

        menu.add_cascade(
            label="Set Domain →",
            menu=domain_menu,
        )

    def _add_domain_node_menu(
            self,
            menu,
            node,
            selected_ids,
    ):
        if node.children:
            submenu = tk.Menu(
                menu,
                tearoff=False,
            )

            # Assignment target for this node.
            submenu.add_command(
                label=node.name,
                command=lambda pid=node.id:
                self._set_domain(selected_ids, pid),
            )

            submenu.add_separator()

            for child in node.children:
                self._add_domain_node_menu(
                    submenu,
                    child,
                    selected_ids,
                )

            menu.add_cascade(
                label=node.name,
                menu=submenu,
            )

        else:
            menu.add_command(
                label=node.name,
                command=lambda pid=node.id:
                self._set_domain(selected_ids, pid),
            )

    def _set_domain(self, task_ids, domain_id):
        for task_id in task_ids:
            self.use_cases.set_domain_on_task_hierarchy(task_id, domain_id)

    def _delete_task(self, domain_id, task_ids):
        self.use_cases.delete_task(domain_id, task_ids)

    def _rename_node(self, task_id):
        current_name = self.app_query.get_task_name(task_id)
        new_task_name = simpledialog.askstring(
            self.localizer.t( "tabs.tasks.display_panel.dialog.rename_node.title" ),
            self.localizer.t( "tabs.tasks.display_panel.dialog.rename_node.prompt" ),
            initialvalue=current_name,
        )
        if new_task_name: self.use_cases.rename_task(task_id, new_task_name)

    def _add_sub_task(self):
        name = simpledialog.askstring(
            self.localizer.t( "tabs.tasks.display_panel.dialog.add_task.title" ),
            self.localizer.t( "tabs.tasks.display_panel.dialog.add_task.prompt" ),
        )

        if not name: return

        self.use_cases.add_task(
            name,
            self._selected_task_id,
            self.app_query.get_selected_domain_id()
        )

    def _add_root_level_task(self):
        name = simpledialog.askstring(
            self.localizer.t("tabs.tasks.display_panel.dialog.add_task.title"),
            self.localizer.t("tabs.tasks.display_panel.dialog.add_task.prompt")
        )
        if not name:
            return

        self.use_cases.add_task(
            name,
            None,
            self.app_query.get_selected_domain_id()
        )

    def handle_theme_changed(self, event: ThemeChanged):
        self.apply_theme(event.theme_cols)