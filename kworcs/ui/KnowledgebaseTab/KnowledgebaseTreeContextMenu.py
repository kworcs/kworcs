import tkinter as tk
from tkinter import ttk
from tkinter import simpledialog

from kworcs.application.dto.ChartThemeColours import ChartThemeColours
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.repositories.ReadModelService import ReadModelService
from kworcs.ui.DomainPanel.DomainSelectionMenu import DomainSelectionMenu


class KnowledgebaseTreeContextMenu:
    def __init__(
            self,
            tree: ttk.Treeview,
            app_query: AppQuery,
            use_cases: UseCases,
            localizer: AppLocalizer,
            read_model_service: ReadModelService,
            domain_selection_menu : DomainSelectionMenu
    ):
        self.tree = tree
        self.app_query = app_query
        self.use_cases = use_cases
        self.localizer = localizer
        self.read_model_service = read_model_service
        self.domain_selection_menu = domain_selection_menu

        self._popup = None
        self._selected_knowledgebase_folder_id = None

    # ------------------------------------------------------------------
    # Colours
    # ------------------------------------------------------------------
    def apply_theme(self, theme_cols: ChartThemeColours):
        self.theme_cols = theme_cols

    def show(self, event):
        tree = self.tree
        iid = tree.identify_row(event.y)
        if not iid:
            self._add_root_level_knowledgebase_folder()
            return
        self._prepare_selection(iid)
        selected_ids = self._get_selected_knowledgebase_folders()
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
        self._selected_knowledgebase_folder_id = int(iid)

    def _get_selected_knowledgebase_folders(self):
        return [int(iid) for iid in self.tree.selection()]

    def _build_menu(self, selected_ids):
        menu = tk.Menu(self.tree, tearoff=0)
        count = len(selected_ids)

        # MULTI SELECTION COMMANDS
        if count >= 1:

            menu.add_command(
                label=self.localizer.t("tabs.knowledge.display_panel.context_menu.move_up"),
                command=lambda: self.use_cases.move_knowledgebase_folder_up(selected_ids)
            )

            menu.add_command(
                label=self.localizer.t("tabs.knowledge.display_panel.context_menu.delete"),
                command=lambda: self._delete_knowledgebase_folder(selected_ids)
            )

            # menu.add_command(
            #     label=self.localizer.t("tabs.knowledge.display_panel.context.promote_task"),
            #     command=lambda: self.use_cases.promote_knowledgebase_folder(domain_id, selected_ids)
            # )

        # SINGLE SELECTION COMMANDS
        if count == 1:
            selected_id = selected_ids[0]
            domain_id = self.app_query.get_task_domain_id(selected_id)
            task_id = int(selected_id)

            menu.add_command(
                label=self.localizer.t("tabs.knowledge.display_panel.context_menu.rename"),
                command=lambda: self._rename_node(selected_id)
            )

            menu.add_command(
                label=self.localizer.t("tabs.knowledge.display_panel.context_menu.open_document"),
                command=lambda:  self.use_cases.open_task_document(domain_id, selected_id, create_if_not_exit=True)
            )

            menu.add_command(
                label=self.localizer.t("tabs.knowledge.display_panel.context_menu.create_sub_folder"),
                command=lambda: self._add_sub_knowledgebase_folder()
            )

            menu.add_command(
                label=self.localizer.t("tabs.workspace.context.add_root_level_knowledgebase_folder"),
                command=lambda: self._add_root_level_knowledgebase_folder()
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

    def _set_domain(self, knowledgebase_folder_ids):
        self.use_cases.set_knowledgebase_folder_parent_id(knowledgebase_folder_ids, None)
        for knowledgebase_folder_id in knowledgebase_folder_ids:
            self.use_cases.set_domain_on_knowledgebase_folder_hierarchy(knowledgebase_folder_id)

    def _delete_knowledgebase_folder(self, knowledgebase_folder_ids):
        self.use_cases.delete_knowledgebase_folder(knowledgebase_folder_ids)

    def _rename_node(self, knowledgebase_folder_id):
        current_name = self.app_query.get_knowledgebase_folder_name(knowledgebase_folder_id)
        new_knowledgebase_folder_name = simpledialog.askstring(
            self.localizer.t( "tabs.knowledge.display_panel.dialog.rename_node.title" ),
            self.localizer.t( "tabs.knowledge.display_panel.dialog.rename_node.prompt" ),
            initialvalue=current_name,
        )
        if new_knowledgebase_folder_name: self.use_cases.rename_knowledgebase_folder(knowledgebase_folder_id, new_knowledgebase_folder_name)

    def _add_sub_knowledgebase_folder(self):
        name = simpledialog.askstring(
            self.localizer.t( "tabs.knowledge.display_panel.dialog.add_knowledgebase_folder.title" ),
            self.localizer.t( "tabs.knowledge.display_panel.dialog.add_knowledgebase_folder.prompt" ),
        )

        if not name: return

        self.use_cases.add_knowledgebase_folder(
            name,
            self._selected_knowledgebase_folder_id
        )

    def _add_root_level_knowledgebase_folder(self):
        name = simpledialog.askstring(
            self.localizer.t("tabs.knowledge.display_panel.dialog.add_knowledgebase_folder.title"),
            self.localizer.t("tabs.knowledge.display_panel.dialog.add_knowledgebase_folder.prompt")
        )
        if not name: return

        self.use_cases.add_knowledgebase_folder(
            name,
            None
        )

