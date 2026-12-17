from tkinter import ttk

from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.stateful_services.PeriodManager import PeriodManager
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo
from kworcs.ui.ChartsTab.BarChartTab import BarChartTab
from kworcs.ui.ChartsTab.LineChartTab import LineChartTab
from kworcs.ui.ChartsTab.PieChartTab import PieChartTab


class ChartsTab(ttk.Frame):
    def __init__(
            self,
            parent : ttk.Notebook,
            localizer : AppLocalizer,
            metrics_repo : MetricsRepo,
            date_manager : PeriodManager,
            period_repo : PeriodRepo,
            app_query : AppQuery,
            theme_mgr : ThemeMgr
    ):
        super().__init__(parent)
        self.parent = parent
        self.localizer = localizer
        self.metrics_repo = metrics_repo 
        self.date_manager = date_manager 
        self.period_repo = period_repo
        self.app_query = app_query
        self.theme_mgr = theme_mgr
        self._build_ui()

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(
            row=0, column=0, sticky="nsew",
            padx=10, # horizontal offset
            pady=10  # vertical offset
        )

        self.pie_charts_tab = PieChartTab(
            self.notebook,
            self.localizer,
            self.metrics_repo,
            self.date_manager,
            self.period_repo,
            self.app_query,
            self.theme_mgr
        )
        self.notebook.add(
            self.pie_charts_tab,
            text=self.localizer.t("tabs.charts.pie_chart_tab.title")
        )

        self.line_plot_tab = LineChartTab(
            self.notebook,
            self.localizer,
            self.metrics_repo,
            self.date_manager,
            self.period_repo,
            self.app_query,
            self.theme_mgr
        )
        self.notebook.add(
            self.line_plot_tab,
            text=self.localizer.t("tabs.charts.line_chart_tab.title")
        )

        self.bar_chart_tab = BarChartTab(
            self.notebook,
            self.localizer,
            self.metrics_repo,
            self.date_manager,
            self.period_repo,
            self.app_query,
            self.theme_mgr
        )
        self.notebook.add(
            self.bar_chart_tab,
            text=self.localizer.t("tabs.charts.bar_chart_tab.title")
        )

        self._tab_titles = {
            self.pie_charts_tab: "tabs.charts.pie_chart_tab.title",
            self.line_plot_tab: "tabs.charts.line_chart_tab.title",
            self.bar_chart_tab: "tabs.charts.bar_chart_tab.title"
        }

    def refresh_language(self):
        for tab, key in self._tab_titles.items():
            self.notebook.tab(tab, text=self.localizer.t(key))
            tab.refresh_language()

    def apply_theme(self, theme_cols):
        self.bar_chart_tab.apply_theme(theme_cols)
        self.line_plot_tab.apply_theme(theme_cols)
        self.pie_charts_tab.apply_theme(theme_cols)
    #
    # def handle_theme_changed(self, event: ThemeChanged):
    #     self.apply_theme(event.theme_cols)