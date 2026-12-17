import logging
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.ui.KnowledgebaseTab.KnowledgebaseTreePanel import KnowledgebaseTreePanel
from kworcs.ui.KnowledgebaseTab.ContextPanel.FolderContextPanel import FolderContextPanel
from kworcs.ui.lib.WidgetFactory import WidgetFactory


@dataclass
class KnowledgebaseTab(ttk.Frame):
    parent: ttk.Notebook
    widget_factory: WidgetFactory

    # def __init__(
    #         self,
    #         master: tkinter.Misc | None = None,
    #         *,
    #         border: tkinter._ScreenUnits = ...,
    #         borderwidth: tkinter._ScreenUnits = ...,
    #         class_: str = "",
    #         cursor: tkinter._Cursor = "",
    #         height: tkinter._ScreenUnits = 0,
    #         name: str = ...,
    #         padding: _Padding = ...,
    #         relief: tkinter._Relief = ...,
    #         style: str = "",
    #         takefocus: tkinter._TakeFocusValue = "",
    #         width: tkinter._ScreenUnits = 0,
    # ):
    #     super().__init__(master, null, border, borderwidth, class_, cursor, height, name, padding, relief, style,
    #                      takefocus, width)
        #self.handle_theme_changed = None

    def handle_theme_changed(self, event: ThemeChanged):
        self.knowledgebase_tree_panel.apply_theme(event.theme_cols)

    def __post_init__(self):
        super().__init__(self.parent)
        self.logger = logging.getLogger(__name__)
        self.logger.debug("INIT")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # --------------------------------------------------------------
        # Upper area: navigation + task projection
        # --------------------------------------------------------------
        self.h_pane = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.h_pane.grid(row=0, column=0, sticky="nsew")

        self.knowledgebase_tree_panel: KnowledgebaseTreePanel = self.widget_factory.create(
            KnowledgebaseTreePanel,
            self.h_pane,
        )
        self.h_pane.add(self.knowledgebase_tree_panel, weight=5)

        self.knowledgebase_context_panel: FolderContextPanel = self.widget_factory.create(
            FolderContextPanel,
            self.h_pane,
        )
        self.h_pane.add(self.knowledgebase_context_panel, weight=1)

        # --------------------------------------------------------------
        # Navigation → task projection
        # --------------------------------------------------------------


