import logging
from tkinter import ttk, simpledialog
import tkinter as tk
import tkinter.font as tkfont

from kworcs.application.Events.KnowledgebaseFolderSelectionChanged import KnowledgebaseFolderSelectionChanged

from kworcs.application.Events.DomainSelectionChanged import DomainSelectionChanged
from kworcs.application.Events.KnowledgebaseHierarchyChanged import KnowledgebaseHierarchyChanged
from kworcs.application.dto.ChartThemeColours import ChartThemeColours
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.events.AdminModeChanged import AdminModeChanged
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo
from kworcs.ui.KnowledgebaseTab.KnowledgebaseTreeContextMenu import KnowledgebaseTreeContextMenu
from kworcs.ui.lib.TreePanel import TreePanel
from kworcs.ui.lib.WidgetFactory import WidgetFactory


class KnowledgebaseTreePanel(TreePanel):
    context_menu_class = KnowledgebaseTreeContextMenu

    def __init__(
        self,
        parent: ttk.PanedWindow,
        app_query: AppQuery,
        use_cases: UseCases,
        localizer: AppLocalizer,
        knowledgebase_folder_repo: KnowledgebaseFolderRepo,
        widget_factory: WidgetFactory,
        context_menu_class = KnowledgebaseTreeContextMenu
    ):
        self.show_completed_tasks = False
        self.logger = logging.getLogger(__name__)

        super().__init__(parent=parent, widget_factory=widget_factory)
        super().__post_init__()
        super().set_tree_style(tree_style="Kworcs.TasksTreeview")
        super().set_context_menu_class(context_menu_class=self.context_menu_class)
        self.app_query = app_query
        self.use_cases = use_cases
        self.localizer = localizer
        self.knowledgebase_folder_repo = knowledgebase_folder_repo
        self.domain_id = None
        self._create_empty_state()
        self.refresh()

    def on_nodes_dropped(
        self,
        node_ids,
        target_id: int,
    ):
        self.logger.debug(f"node {node_ids} dropped on to {target_id}")
        self.use_cases.set_knowledgebase_folder_parent_id(node_ids, target_id)
        self.refresh()

    # ------------------------------------------------------------------
    # Empty state
    # ------------------------------------------------------------------

    def _create_empty_state(self):
        style = ttk.Style()

        border_color = style.lookup(
            "Treeview",
            "bordercolor",
        )

        if not border_color:
            border_color = style.lookup(
                "Treeview",
                "background",
            )

        self.empty_state = tk.Frame(
            self.tree_frame,
            bg=style.lookup(
                "TFrame",
                "background",
            ),
            bd=0,
            highlightthickness=1,
            highlightbackground=border_color,
            highlightcolor=border_color,
        )

        self.empty_state.place(
            relx=0,
            rely=0,
            relwidth=1,
            relheight=1,
        )

        self.empty_state_content = ttk.Frame(
            self.empty_state,
        )

        self.empty_state_content.place(
            relx=0.5,
            rely=0.5,
            anchor=tk.CENTER,
        )

        self.empty_state_message = ttk.Label(
            self.empty_state_content,
            text="No knowledgebase folders created yet.",
        )
        self.empty_state_message.pack(
            side=tk.LEFT,
            padx=(0, 5),
        )

        default_font = tkfont.nametofont("TkDefaultFont")
        link_font = default_font.copy()
        link_font.configure(underline=True)

        self.create_knowledgebase_folder_link = ttk.Label(
            self.empty_state_content,
            text="Create a Knowledgebase Folder",
            cursor="hand2",
            font=link_font,
        )
        self.create_knowledgebase_folder_link.pack(
            side=tk.LEFT,
        )

        self.create_knowledgebase_folder_link.bind(
            "<Button-1>",
            self._on_create_first_knowledgebase_folder_clicked,
        )

        self.empty_state.place_forget()

    def _show_empty_state(self):
        self.tree.pack_forget()

        self.empty_state.place(
            relx=0,
            rely=0,
            relwidth=1,
            relheight=1,
        )

    def _show_knowledgebase_tree(self):
        self.empty_state.place_forget()

        self.tree.pack(
            fill=tk.BOTH,
            expand=True,
            padx=5,  # horizontal offset
            pady=5  # vertical offset
        )

    def _on_create_first_knowledgebase_folder_clicked(self, event=None):
        name = simpledialog.askstring(
            self.localizer.t( "tabs.knowledge.display_panel.dialog.add_knowledgebase_folder.title" ),
            self.localizer.t( "tabs.knowledge.display_panel.dialog.add_knowledgebase_folder.prompt" ),
        )

        if not name: return
        self.use_cases.add_knowledgebase_folder(name, 0)

        knowledgebase_folder_id = self.app_query.get_knowledgebase_folder_id_from_name(name)
        self.use_cases.set_selected_knowledgebase_folder(knowledgebase_folder_id)

        self.refresh()


    # ------------------------------------------------------------------
    # Domain
    # ------------------------------------------------------------------

    def refresh(self):
        roots = self.app_query.get_projected_knowledgebase_hierarchy()

        if not roots:
            self._show_empty_state()
            return

        self._show_knowledgebase_tree()
        self.update_tree(roots)
        self.select_node(
            self.app_query.get_selected_knowledgebase_folder()
        )

    def handle_knowledgebase_hierarchy_changed(self, event: KnowledgebaseHierarchyChanged | None = None) -> None:
        print("KnowledgebasePanel::handle_knowledgebase_hierarchy_changed")
        self.refresh()

    # ------------------------------------------------------------------
    # Selection
    # ------------------------------------------------------------------

    def on_node_selected(self, knowledgebase_folder_id: int):
        knowledgebase_folder_name = self.app_query.get_knowledgebase_folder_name(knowledgebase_folder_id)
        if knowledgebase_folder_name is None: return
        print("Knowledgebase Panel tree node selection event with node %s (name = %s)", knowledgebase_folder_id, knowledgebase_folder_name)
        domain_id = self.app_query.get_persisted_selected_domain_id()

        # self.logger.debug(
        #     f"""in TasksPanel:on_node_selected
        #     node_id : {node_id},
        #     selected_node_name : {selected_node_name},
        #     selected_node_projection_id : {selected_node_projection_id},
        #     selected_node_projection_name : {selected_node_projection_name},
        #     persisted_domain_id : {persisted_domain_id},
        #     persisted_selected_projection_name : {persisted_selected_projection_name},
        #     persisted_selected_task_id : {persisted_selected_task_id},
        #     domain_id : {domain_id},
        #     selected_projection_name : {selected_projection_name},
        #     """
        # )
        # self.logger.debug(
        #     f"""in TasksPanel:on_node_selected
        #     selected_node_name : {selected_node_name},
        #     selected_node_projection_name : {selected_node_projection_name},
        #     persisted_selected_projection_name : {persisted_selected_projection_name},
        #     selected_projection_name : {selected_projection_name},
        #     """
        # )
        #if self.app_query.get_selected_task(domain_id) == node_id: return
        self.logger.debug(f"set_selected_knowledgebase_folder(knowledgebase_folder_id) {knowledgebase_folder_id}")
        self.use_cases.set_selected_knowledgebase_folder(knowledgebase_folder_id)

    # ------------------------------------------------------------------
    # knowledgebase_folder selection
    # ------------------------------------------------------------------
    def set_knowledgebase_folder_selection(self, event: KnowledgebaseFolderSelectionChanged):
        print("KnowledgebasePanel::set_knowledgebase_folder_selection")
        selected = self.tree.selection()

        if selected:
            selected_node_id = selected[0]
        else:
            selected_node_id = None

        if selected_node_id and int(selected_node_id) == event.knowledgebase_folder_id:
            return

        if event.knowledgebase_folder_id is not None:
            self.tree.selection_set(event.knowledgebase_folder_id)

    def handle_admin_mode_changed(self, event: AdminModeChanged):
        print("KnowledgebasePanel::handle_admin_mode_changed")
        self.admin_mode = event.admin_mode
        self.refresh()

    def _on_tree_open(self, event=None):
        iid = self.tree.focus()
        if iid:
            print(f"open tree node {iid}")
            self.knowledgebase_folder_repo.set_scalar_where_id("is_collapsed", 0, iid)

    def _on_tree_close(self, event=None):
        iid = self.tree.focus()
        if iid:
            print(f"close tree node {iid}")
            self.knowledgebase_folder_repo.set_scalar_where_id("is_collapsed", 1, iid)

    # def apply_theme(self, theme_cols: ChartThemeColours):
    #     self.theme_cols = theme_cols
    #
    # def handle_theme_changed(self, event: ThemeChanged):
    #     self.apply_theme(event.theme_cols)