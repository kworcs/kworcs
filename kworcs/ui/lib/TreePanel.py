import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

from kworcs.application.dto.ChartThemeColours import ChartThemeColours
from kworcs.infrastructure.database.dto.node import NodeDTO
from kworcs.ui.lib.WidgetFactory import WidgetFactory

@dataclass
class TreePanel(ttk.Frame):
    parent: ttk.Frame
    widget_factory: WidgetFactory

    def __post_init__(self):
        super().__init__(self.parent)

        #

        # self.tree_style = tree_style
        # self.context_menu_class = self.context_menu_class

        self._drag_node_ids = []
        self._drag_target_id = None
        self._dragging = False
        self._drop_target_iid = None

        # Drag state
        self.drag_and_drop = True
        self._drag_node_ids = []
        self._drag_target_id = None
        self._dragging = False
        self._drop_target_iid = None

        self.theme_cols = None

        self.tree_style = None
        #self.context_menu = None

        #self.context_menu_class = None

        self.create_widgets()

    def set_tree_style(self, tree_style:str):
        self.tree_style = tree_style

    def set_context_menu_class(self, context_menu_class:str):
        self.context_menu_class = context_menu_class

    # ------------------------------------------------------------------
    # Widget creation
    # ------------------------------------------------------------------

    def create_widgets(self):
        self.tree_frame = ttk.Frame(self)
        self.tree_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.tree = ttk.Treeview(
            self.tree_frame,
            show="tree",
            selectmode="extended",
            style=self.tree_style,
        )

        self.tree.heading("#0", text="Name")
        self.tree.column("#0", anchor="w", stretch=True)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<<TreeviewOpen>>", self._on_tree_open)
        self.tree.bind("<<TreeviewClose>>", self._on_tree_close)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.bind("<Button-3>", self._on_tree_right_click)
        if self.drag_and_drop:
            self.tree.tag_configure("drop_target", background="#dbeafe")
            self.tree.bind("<Button-1>", self._on_tree_left_click, add="+")
            self.tree.bind("<B1-Motion>", self._on_tree_drag)
            self.tree.bind("<ButtonRelease-1>", self._on_tree_drop)

        if self.context_menu_class is not None:
            self.context_menu = self.widget_factory.create(
                self.context_menu_class,
                self.tree,
            )

    def _on_tree_open(self, event=None):
        pass
        iid = self.tree.focus()

        if iid:
            print(f"open tree node {iid}")
            # self.use_cases.set_node_collapsed(
            #     int(iid),
            #     False,
            # )

    def _on_tree_close(self, event=None):
        pass
        iid = self.tree.focus()

        if iid:
            print(f"close tree node {iid}")
            # self.use_cases.set_node_collapsed(
            #     int(iid),
            #     True,
            # )


    # ------------------------------------------------------------------
    # Colours
    # ------------------------------------------------------------------
    def apply_theme(self, theme_cols: ChartThemeColours):
        if self.context_menu is None: return
        self.context_menu.apply_theme(theme_cols)

    # ------------------------------------------------------------------
    # Tree population
    # ------------------------------------------------------------------
    def update_tree(self, roots):
        self.tree.delete(*self.tree.get_children())
        if roots is None:return
        for root in roots:
            if root is not None:
                self._insert_node(root)

    def _insert_node(self, node: NodeDTO, parent_iid: str = ""):
        iid = str(node.id)

        self.tree.insert(
            parent_iid, tk.END, iid=iid, text=node.name,
            values=node.id,
            open=not node.is_collapsed
        )

        for child in node.children:
            self._insert_node(child, iid)

    # ------------------------------------------------------------------
    # Selection
    # ------------------------------------------------------------------
    def _on_tree_select(self, event=None):
        selected = self.tree.selection()
        if not selected:return
        node_id = int(selected[0])
        self.on_node_selected(node_id)

    def on_node_selected(self, node_id: int):
        pass

    # ------------------------------------------------------------------
    # Click
    # ------------------------------------------------------------------

    def _cancel_drag(self):
        self._clear_drop_target()
        self._clear_drag_state()

    def _on_tree_right_click(self, event):
        if self._dragging:
            self._cancel_drag()
        self.context_menu.show(event)

    # ------------------------------------------------------------------
    # Drag and drop
    # ------------------------------------------------------------------

    def _on_tree_left_click(self, event):
        iid = self.tree.identify_row(event.y)
        if not iid:return
        selected = self.tree.selection()
        self._drag_target_id = None
        self._dragging = False
        if iid in selected and len(selected) > 1:
            self._drag_node_ids = [
                int(x)
                for x in selected
            ]

            self._dragging = False

            return "break"

        self.after_idle(
            self._prepare_drag_selection,
            iid,
        )

    def _prepare_drag_selection(self, iid):
        selected = self.tree.selection()

        if iid in selected:
            self._drag_node_ids = [
                int(x)
                for x in selected
            ]
        else:
            self._drag_node_ids = [
                int(iid)
            ]

    def _on_tree_drag(self, event):
        if not self._drag_node_ids:
            return

        self._dragging = True

        iid = self.tree.identify_row(event.y)

        if iid:
            self._highlight_drop_target(iid)
            self._drag_target_id = int(iid)
        else:
            self._clear_drop_target()
            self._drag_target_id = None

    def _highlight_drop_target(self, iid):
        if iid == self._drop_target_iid:
            return

        self._clear_drop_target()

        self._drop_target_iid = iid

        if iid is not None:
            self.tree.item(
                iid,
                tags=("drop_target",),
            )

    def _clear_drop_target(self):
        iid = self._drop_target_iid

        self._drop_target_iid = None

        if iid is None:
            return

        if self.tree.exists(iid):
            self.tree.item(
                iid,
                tags=(),
            )

    def _on_tree_drop(self, event):
        try:
            if not self._dragging:
                return

            target_iid = self.tree.identify_row(event.y)

            if not target_iid:
                return

            target_id = int(target_iid)

            # Do not allow dropping a node onto itself.
            if target_id in self._drag_node_ids:
                return

            self.on_nodes_dropped(
                self._drag_node_ids,
                target_id,
            )

        finally:
            self._clear_drop_target()
            self._clear_drag_state()

    def on_nodes_dropped(
        self,
        node_ids,
        target_id: int,
    ):
        """
        Called when nodes are dropped onto another node.

        Subclasses must implement the actual move operation.
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement "
            "on_nodes_dropped()"
        )

    def _clear_drag_state(self):
        self._drag_node_ids = []
        self._drag_target_id = None
        self._dragging = False

    # ------------------------------------------------------------------
    # Convenience methods
    # ------------------------------------------------------------------

    def get_selected_node_ids(self):
        return [
            int(iid)
            for iid in self.tree.selection()
        ]

    def get_selected_node_id(self):
        selected = self.get_selected_node_ids()

        if not selected:
            return None

        return selected[0]

    def select_node(self, node_id: int):
        """
        Select a node programmatically.
        """

        iid = str(node_id)

        if not self.tree.exists(iid):
            return

        self.tree.selection_set(iid)
        self.tree.focus(iid)
        self.tree.see(iid)

    # def on_nodes_dropped(self, node_ids, target_id):
    #     for node_id in node_ids:
    #         self.use_cases.change_task_parent_id(
    #             node_id,
    #             target_id,
    #         )
