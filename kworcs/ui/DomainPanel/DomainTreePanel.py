import logging
from dataclasses import dataclass
from tkinter import ttk

from kworcs.application.Events.publishers.DomainSelectionChangedPublisher import DomainSelectionChangedPublisher
from kworcs.application.Events.DomainHierarchyChanged import DomainHierarchyChanged
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.fsm.TaskManagerFSMDispatcher import TaskManagerFSMDispatcher
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.ui.DomainPanel.DomainContextMenu import DomainContextMenu
from kworcs.ui.lib.TreePanel import TreePanel
from kworcs.ui.lib.WidgetFactory import WidgetFactory


@dataclass
class DomainTreePanel(TreePanel):
    parent: ttk.PanedWindow
    app_query: AppQuery
    use_cases: UseCases
    localizer: AppLocalizer
    domain_repo: DomainRepo
    widget_factory: WidgetFactory
    projection_selection_changed_publisher : DomainSelectionChangedPublisher
    context_menu_class = DomainContextMenu

    # class TreePanel(ttk.Frame):
    #
    #     def __init__(
    #             self,
    #             parent: ttk.Frame,
    #             use_cases: UseCases,
    #             localizer: AppLocalizer,
    #             widget_factory: WidgetFactory,
    #             tree_style: str,
    #             context_menu_class: type | None = None,
    #     ):
    #
    def __post_init__(self):
        #super().__init__(parent=self.parent, widget_factory=self.widget_factory)
        super().__post_init__()
        super().set_tree_style(tree_style="Kworcs.TasksTreeview")
        super().set_context_menu_class(context_menu_class=self.context_menu_class)
        # super().__init__(
        #     self.parent,
        #     self.use_cases,
        #     self.localizer,
        #     self.widget_factory,
        #     context_menu_class = self.context_menu_class,
        #     tree_style="Treeview"
        # )
        #self.refresh()
        self.logger = logging.getLogger(__name__)


    def on_nodes_dropped(
        self,
        node_ids,
        target_id: int,
    ):
        self.use_cases.change_domain_parent_id(node_ids, target_id)
        self.refresh()

    # ------------------------------------------------------------------
    # Domain
    # ------------------------------------------------------------------

    def refresh(self, event = None):
        roots = self.app_query.get_projected_domain_hierarchy()
        self.update_tree(roots)
        domain_id = self.app_query.get_persisted_selected_domain_id()
        self.select_node(domain_id)

    def handle_domain_hierarchy_changed(self, event : DomainHierarchyChanged):
        print("DomainPanel::handle_domain_hierarchy_changed")
        self.refresh()

    # ------------------------------------------------------------------
    # Selection
    # ------------------------------------------------------------------

    def on_node_selected(self, node_id: int):
        node_name = self.app_query.get_domain_name(node_id)
        if self.app_query.get_selected_domain_id() == int(node_id):
            self.logger.debug("DomainPanel tree node REPEAT selection event with node %s (name = %s) - returning", node_id, node_name)
            return
        self.logger.debug("DomainPanel tree node selection event with node %s (name = %s)", node_id, node_name)
        self.use_cases.set_selected_domain(node_id)

    def _on_tree_open(self, event=None):
        iid = self.tree.focus()

        if iid:
            print(f"open tree node {iid}")
            # self.use_cases.set_node_collapsed(
            #     int(iid),
            #     False,
            # )

    def _on_tree_close(self, event=None):
        iid = self.tree.focus()

        if iid:
            print(f"close tree node {iid}")
            # self.use_cases.set_node_collapsed(
            #     int(iid),
            #     True,
            # )