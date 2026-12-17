import logging
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.events.DomainExplorerVisibleChanged import DomainExplorerVisibleChanged
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.ui.ChartsTab.ChartsTab import ChartsTab
from kworcs.ui.DomainPanel.DomainTreePanel import DomainTreePanel
from kworcs.ui.ReportsTab.ReportsTab import ReportsTab
from kworcs.ui.StatusPanel.StatusPanel import StatusPanel
from kworcs.ui.TasksTab.PlanningTab import PlanningTab
from kworcs.ui.lib.WidgetFactory import WidgetFactory


@dataclass
class WorkTab(ttk.Frame):
    parent: ttk.Notebook
    widget_factory: WidgetFactory
    app_query : AppQuery
    app_localizer: AppLocalizer

    def __post_init__(self):
        super().__init__(self.parent)
        self.logger = logging.getLogger(__name__)
        self.logger.debug("INIT")

        self.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.h_pane = ttk.PanedWindow(
            self,
            orient=tk.HORIZONTAL,
        )
        self.h_pane.grid(
            row=0,
            column=0,
            sticky="nsew",
        )
        self.h_pane.rowconfigure(0, weight=1)
        self.h_pane.columnconfigure(0, weight=1)

        self.domain_panel: DomainTreePanel = self.widget_factory.create(
            DomainTreePanel,
            self.h_pane,
        )
        self.h_pane.add(
            self.domain_panel,
            weight=0,
        )

        self.root_frame = ttk.Frame(self.h_pane)

        self.root_frame.grid(row=0, column=0, sticky="nsew")
        self.root_frame.rowconfigure(1, weight=1)
        self.root_frame.columnconfigure(0, weight=1)


        self.work_notebook = ttk.Notebook(self.root_frame)
        self.work_notebook.grid(
            row=1,
            column=0,
            sticky="nsew",
        )

        self.h_pane.add(
            self.root_frame,
            weight=1,
        )

        self._create_work_tabs()

        self.init_domain_tab()

        # --------------------------------------------------------------
        # Bottom: existing control panel
        # --------------------------------------------------------------

        self.status_panel = self.widget_factory.create(
            StatusPanel,
            self,
        )

        self.status_panel.grid(
            row=1,
            column=0,
            sticky="ew",
        )

        self.domain_panel.refresh()

    def _create_work_tabs(self):

        self.planning_tab:PlanningTab = self.widget_factory.create(
            PlanningTab,
            self.work_notebook,
        )

        self.reports_tab:ReportsTab = self.widget_factory.create(
            ReportsTab,
            self.work_notebook,
        )

        self.charts_tab:ChartsTab = self.widget_factory.create(
            ChartsTab,
            self.work_notebook,
        )



        self._tabs = (
            (self.planning_tab, "tabs.workspace.title"),
            (self.reports_tab, "tabs.reports.title"),
            (self.charts_tab, "tabs.charts.title"),
            #(self.developer_tab, "tabs.developer.title"),
        )

        # Add the tabs once.
        for tab, key in self._tabs:
            self.work_notebook.add(
                tab,
                text=self.app_localizer.t(key),
            )



    def init_domain_tab(self):
        domain_explorer_visible = self.app_query.get_persisted_domain_explorer_visible_state()
        # domain_explorer_visible = (
        #     self.app_query.app_state_repo.get_flag(
        #         "domain_explorer_visible"
        #     )
        # )

        if domain_explorer_visible:
            self._show_domain_explorer()
        else:
            self._hide_domain_explorer()

    def _show_domain_explorer(self):
        if str(self.domain_panel) not in self.h_pane.panes():
            self.h_pane.insert(
                0,
                self.domain_panel,
                weight=0,
            )

    def _hide_domain_explorer(self):
        if str(self.domain_panel) in self.h_pane.panes():
            self.h_pane.forget(self.domain_panel)



    # Colour
    def apply_theme(self, theme_cols):
        self.knowledgebase_tree_panel.apply_theme(theme_cols)

    def set_theme(self, theme_name: str, chart_theme):
        self.domain_panel.apply_theme(chart_theme)
        self.charts_tab.apply_theme(chart_theme)
        self.planning_tab.apply_theme(chart_theme)

    def refresh_language(self):
        self.status_panel.refresh_language()
        self.reports_tab.refresh_language()
        self.charts_tab.refresh_language()

    def setup_tab_titles(self):
        for tab, key in self._tabs:
            self.work_notebook.tab(
                tab,
                text=self.app_localizer.t(key),
            )

    # ------------------------------------------------------------------
    # "handle_" Event handling
    # ------------------------------------------------------------------
    def handle_theme_changed(self, event: ThemeChanged):
        self.set_theme(
            event.theme_name,
            event.theme_cols
        )

    def handle_on_domain_explorer_visible_changed(self, event: DomainExplorerVisibleChanged):
        if event.is_visible:
            self._show_domain_explorer()
        else:
            self._hide_domain_explorer()
