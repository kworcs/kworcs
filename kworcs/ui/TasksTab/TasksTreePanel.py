import logging
from dataclasses import dataclass
from tkinter import ttk, simpledialog
import tkinter as tk
import tkinter.font as tkfont

from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.application.Events.DomainSelectionChanged import DomainSelectionChanged
from kworcs.application.Events.TaskSelectionChanged import TaskSelectionChanged
from kworcs.application.Events.TaskHierarchyChanged import TaskHierarchyChanged
from kworcs.application.dto.ChartThemeColours import ChartThemeColours
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.events.AdminModeChanged import AdminModeChanged
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.dto.node import NodeDTO
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.ui.TasksTab.TreeContextMenu import TreeContextMenu
from kworcs.ui.lib.TreePanel import TreePanel
from kworcs.ui.lib.WidgetFactory import WidgetFactory

@dataclass
class TasksTreePanel(TreePanel):
    context_menu_class = TreeContextMenu

    parent: ttk.PanedWindow
    app_query: AppQuery
    use_cases: UseCases
    localizer: AppLocalizer
    task_repo: TaskRepo
    widget_factory: WidgetFactory
    theme_mgr: ThemeMgr


    def __post_init__(self):

        self.show_completed_tasks = False
        self.logger = logging.getLogger(__name__)

        super().__post_init__()
        super().set_tree_style(tree_style = "Kworcs.TasksTreeview")
        super().set_context_menu_class(context_menu_class = self.context_menu_class)
            # parent=parent,
            # use_cases=use_cases,
            # localizer=localizer,
            # widget_factory=widget_factory,
            #,
        #)

        self.domain_id = None
        self._create_empty_state()
        self.refresh()

    # ------------------------------------------------------------------
    # Empty state
    # ------------------------------------------------------------------

    def _create_empty_state(self):
        #style = ttk.Style()
        style = self.theme_mgr.style

        border_color = style.lookup(style="Treeview", option="bordercolor")
        if not border_color:
            border_color = style.lookup(style="Treeview", option="background")

        self.empty_state = tk.Frame(
            self.tree_frame,
            bg=style.lookup(style="TFrame", option="background"),
            bd=0, highlightthickness=1, highlightbackground=border_color, highlightcolor=border_color,
        )

        self.empty_state.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.empty_state_content = ttk.Frame(self.empty_state)
        self.empty_state_content.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.empty_state_message = ttk.Label(self.empty_state_content, text="No tasks created yet.")
        self.empty_state_message.pack(side=tk.LEFT, padx=(0, 5))
        default_font = tkfont.nametofont("TkDefaultFont")
        link_font = default_font.copy()
        link_font.configure(underline=True)
        self.create_task_link = ttk.Label(
            self.empty_state_content, text="Create a task", cursor="hand2", font=link_font
        )
        self.create_task_link.pack(side=tk.LEFT)
        self.create_task_link.bind("<Button-1>", self._on_create_first_task_clicked)
        self.empty_state.place_forget()

    def _show_empty_state(self):
        self.tree.pack_forget()
        self.empty_state.place(relx=0, rely=0, relwidth=1, relheight=1)

    def _show_task_tree(self):
        self.empty_state.place_forget()
        self.tree.pack(
            fill=tk.BOTH, expand=True,
            padx=5, # horizontal offset
            pady=5  # vertical offset
        )

    # ------------------------------------------------------------------
    # Domain
    # ------------------------------------------------------------------

    def refresh(self):
        domain_id = self.app_query.get_persisted_selected_domain_id()
        print(f"Updating tasks tree with show_completed_tasks = {self.show_completed_tasks}")
        roots = self.app_query.get_projected_task_hierarchy(domain_id, self.show_completed_tasks)
        if roots:
            self._show_task_tree()
            self.update_tree(roots)
        else:
            self._show_empty_state()
        selected_task_id = self.app_query.get_selected_task(domain_id)
        self.select_node(selected_task_id)

    def set_show_completed_tasks(self, show_completed_tasks : bool) -> None:
        self.show_completed_tasks = show_completed_tasks

    # ------------------------------------------------------------------
    # _ON HANDLERS
    # ------------------------------------------------------------------
    def _on_tree_open(self, event=None):
        iid = self.tree.focus()
        if iid:
            print(f"open tree node {iid}")
            self.task_repo.set_scalar_where_id("is_collapsed", 0, iid)

    def _on_tree_close(self, event=None):
        iid = self.tree.focus()
        if iid:
            print(f"close tree node {iid}")
            self.task_repo.set_scalar_where_id("is_collapsed", 1, iid)

    def _on_create_first_task_clicked(self, event=None):
        domain_id = self.app_query.get_persisted_selected_domain_id()
        if domain_id is None: return
        name = simpledialog.askstring(
            self.localizer.t( "tabs.tasks.display_panel.dialog.add_task.title" ),
            self.localizer.t( "tabs.tasks.display_panel.dialog.add_task.prompt" ),
        )
        if not name: return
        self.use_cases.add_task(name, 0, domain_id)
        task_id = self.app_query.get_task_id_from_task_name(name)
        self.use_cases.set_selected_task(task_id, domain_id)
        self.refresh()

    # ------------------------------------------------------------------
    # ON HANDLERS
    # ------------------------------------------------------------------
    def on_node_selected(self, node_id: int):
        task_name = self.app_query.get_task_name(node_id)
        self.logger.debug("TasksPanel tree node selection event with node %s (name = %s)", node_id, task_name)
        domain_id = self.app_query.get_persisted_selected_domain_id()
        self.use_cases.set_selected_task(
            node_id,
            domain_id
        )

    def on_nodes_dropped(self, node_ids, target_id: int):
        self.use_cases.change_task_parent_id(node_ids, target_id)
        self.refresh()

    # ------------------------------------------------------------------
    # HANDLERS
    # ------------------------------------------------------------------
    def handle_admin_mode_changed(self, event: AdminModeChanged):
        print("TasksPanel::handle_admin_mode_changed")
        self.admin_mode = event.admin_mode
        self.refresh()

    def handle_task_selection_changed(
        self,
        event: TaskSelectionChanged,
    ):
        print("TasksPanel::handle_task_selection_changed")
        selected = self.tree.selection()
        if selected:
            selected_node_id = selected[0]
        else:
            selected_node_id = None
        if selected_node_id and int(selected_node_id) == event.task_id: return
        if event.task_id is not None: self.tree.selection_set(event.task_id)

    def handle_domain_selection_changed(self, event: DomainSelectionChanged):
        print("TasksPanel::handle_domain_selection_changed")
        self.refresh()

    def handle_task_hierarchy_changed(self, event: TaskHierarchyChanged | None=None) -> None:
        print("TasksPanel::handle_task_hierarchy_changed")
        projection_id = self.app_query.get_persisted_selected_domain_id()
        roots = self.app_query.get_projected_task_hierarchy(projection_id)
        if not roots:
            self._show_empty_state()
            return
        self._show_task_tree()
        self.tree.delete(*self.tree.get_children())

        def insert(node: NodeDTO, domain_id: int, parent_iid: str = "") -> None:
            iid = str(node.id)
            self.tree.insert(
                parent_iid, tk.END, iid=iid, text=node.name, values=(domain_id, node.id),
                open=not(node.is_collapsed),
            )

            for child in node.children:
                insert(child, domain_id, iid)

        for root in roots:
            if root: insert(root, projection_id)

    # def apply_theme(self, theme_cols: ChartThemeColours):
    #     self.theme_cols = theme_cols
    #
    # def handle_theme_changed(self, event: ThemeChanged):
    #     self.apply_theme(event.theme_cols)