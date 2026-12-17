
from datetime import datetime
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.application.dto.ChartThemeColours import ChartThemeColours
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.stateful_services.PeriodManager import PeriodManager
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo
from kworcs.ui.lib.PeriodSelectorWidget import PeriodSelectorWidget


class LineChartTab(ttk.Frame):

    PERIOD_TYPES = [
        "week",
        "month",
        "quarter",
        "year",
    ]

    GRANULARITIES = [
        "day",
        "week",
        "month",
        "year",
    ]

    def __init__(
        self,
        parent,
        localizer: AppLocalizer,
        metrics_repo: MetricsRepo,
        date_manager: PeriodManager,
        period_repo: PeriodRepo,
        app_query : AppQuery,
        theme_mgr : ThemeMgr
    ):
        super().__init__(parent)

        self.localizer = localizer
        self.metrics_repo = metrics_repo
        self.date_manager = date_manager
        self.app_query = app_query
        self.theme_mgr = theme_mgr
        self.theme_cols: ChartThemeColours | None = None

        self.period_selector = PeriodSelectorWidget(
            self,
            self.localizer,
            self.date_manager,
            self.PERIOD_TYPES,
            on_change=self.refresh_chart,
        )

        self._create_figure()

    # ------------------------------------------------------------------
    # Figure
    # ------------------------------------------------------------------

    def _create_figure(self):
        self.figure = Figure(
            figsize=(8, 5),
            dpi=100,
        )

        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self,
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10,
        )

    # ------------------------------------------------------------------
    # Chart
    # ------------------------------------------------------------------

    def refresh_chart(self):
        if not self.period_selector.dates_var.get():
            return

        localised_period, english_period = (
            self.period_selector.get_range_localised_and_english()
        )

        localised_granularity, english_granularity = (
            self.period_selector.get_granularity_localised_and_english()
        )

        period_id = self.period_selector.get_selected_period_id()

        selected_domain_id = self.app_query.get_selected_domain_id()
        result = self.metrics_repo.get_duration_series(
            period_type=english_period,
            period_id=period_id,
            granularity=english_granularity,
            domain_id=selected_domain_id
        )

        # chart_labels = [
        #     datetime.fromisoformat(label)
        #     for label in result.labels
        # ]

        chart_labels = self._get_chart_dates(
            result.labels,
            english_granularity,
        )

        self.ax.clear()

        self._plot_task_series(
            chart_labels,
            result,
        )

        self._configure_axes(
            localised_period=localised_period,
            localised_granularity=localised_granularity,
        )

        self._configure_legend()

        self.figure.tight_layout()
        self.canvas.draw()

    def _get_chart_dates(self, labels, granularity):
        if granularity == "day":
            return [
                datetime.strptime(label, "%Y-%m-%d")
                for label in labels
            ]

        if granularity == "week":
            return [
                datetime.strptime(label + "-1", "%G-W%V-%u")
                for label in labels
            ]

        if granularity == "month":
            return [
                datetime.strptime(label, "%Y-%m")
                for label in labels
            ]

        if granularity == "quarter":
            return [
                datetime(
                    int(label[:4]),
                    (int(label[-1]) - 1) * 3 + 1,
                    1,
                )
                for label in labels
            ]

        if granularity == "year":
            return [
                datetime.strptime(label, "%Y")
                for label in labels
            ]

        raise ValueError(f"Unsupported granularity: {granularity}")

    def _plot_task_series(self, chart_labels, result):
        for task_id, values in result.task_series.items():
            self.ax.plot(
                chart_labels,
                values,
                marker="o",
                label=result.task_names[task_id],
            )

    def _configure_axes(
        self,
        localised_period: str,
        localised_granularity: str,
    ):
        if self.theme_cols is None:
            self.theme_cols = self.theme_mgr.get_chart_theme()

        foreground = self.theme_cols.foreground

        self.ax.set_ylabel(
            self.localizer.t(
                "tabs.charts.line_chart_tab.chart.ylabel_hours"
            ),
            color=foreground,
        )

        self.ax.set_xlabel(
            localised_granularity.capitalize(),
            color=foreground,
        )

        self.ax.set_title(
            self.localizer.t(
                "tabs.charts.line_chart_tab.chart.title",
                period_type=localised_period.capitalize(),
                granularity=localised_granularity,
            ),
            color=foreground,
        )

        self.ax.tick_params(
            axis="x",
            rotation=45,
            colors=foreground,
            labelcolor=foreground,
        )

    def _configure_legend(self):
        if self.period_selector.show_legend():
            self.ax.legend()

    # ------------------------------------------------------------------
    # Language
    # ------------------------------------------------------------------

    def refresh_language(self):
        self.period_selector.refresh_language()
        self.refresh_chart()

    # ------------------------------------------------------------------
    # Theme
    # ------------------------------------------------------------------

    def apply_theme(self, theme_cols: ChartThemeColours):
        self.theme_cols = theme_cols

        background = theme_cols.background
        foreground = theme_cols.foreground

        self.figure.patch.set_facecolor(background)
        self.ax.set_facecolor(background)

        self.ax.tick_params(
            colors=foreground,
            labelcolor=foreground,
        )

        self.ax.xaxis.label.set_color(foreground)
        self.ax.yaxis.label.set_color(foreground)
        self.ax.title.set_color(foreground)

        for spine in self.ax.spines.values():
            spine.set_color(foreground)

        for text in self.ax.texts:
            text.set_color(foreground)

        self.refresh_chart()

    def handle_theme_changed(self, event: ThemeChanged):
        self.apply_theme(event.theme_cols)


# from datetime import datetime
# from tkinter import ttk
#
# from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# from matplotlib.figure import Figure
#
# from kworcs.application.i18n.Localizer import AppLocalizer
# from kworcs.domain.stateful_services.PeriodManager import PeriodManager
# from kworcs.infrastructure.db.repositories.MetricsRepo import MetricsRepo
# from kworcs.infrastructure.db.repositories.PeriodRepo import PeriodRepo
# from kworcs.ui.Tkinter.widgets.PeriodSelectorWidget import PeriodSelectorWidget
# from kworcs.application.dto.ChartThemeColours import ChartThemeColours
#
#
# class LineChartTab(ttk.Frame):
#
#     PERIOD_TYPES = [
#         "week",
#         "month",
#         "quarter",
#         "year"
#     ]
#
#     GRANULARITIES = [
#         "day",
#         "week",
#         "month",
#         "year"
#     ]
#
#     def __init__(
#             self,
#             parent,
#             localizer : AppLocalizer,
#             metrics_repo: MetricsRepo,
#             date_manager: PeriodManager,
#             period_repo: PeriodRepo
#     ):
#         super().__init__(parent)
#         self.localizer = localizer
#
#         self.metrics_repo = metrics_repo
#         self.date_manager = date_manager
#         self.period_repo = period_repo
#
#         self.period_selector = PeriodSelectorWidget(
#             self,
#             self.localizer,
#             self.date_manager,
#             self.PERIOD_TYPES,
#             on_change=self.refresh_chart
#         )
#
#         #
#         # Figure
#         #
#
#         self.figure = Figure(
#             figsize=(8, 5),
#             dpi=100
#         )
#
#         self.ax = self.figure.add_subplot(111)
#
#         self.canvas = FigureCanvasTkAgg(
#             self.figure,
#             master=self
#         )
#
#         self.canvas.get_tk_widget().pack(
#             fill="both",
#             expand=True,
#             padx=10,
#             pady=10
#         )
#
#     def refresh_chart(self):
#
#         if not self.period_selector.dates_var.get():
#             return
#
#         localised_period, english_period = self.period_selector.get_range_localised_and_english()
#         period_id = self.period_selector.get_selected_period_id()
#         localised_granularity, english_granularity = self.period_selector.get_granularity_localised_and_english()
#
#         result = self.metrics_repo.get_duration_series(
#             period_type=english_period,
#             period_id=period_id,
#             granularity=english_granularity
#         )
#
#         chart_labels = [
#             datetime.strptime(label, "%Y-%m-%d")
#             for label in result.labels
#         ]
#
#         self.ax.clear()
#
#         for task_id, values in result.task_series.items():
#             self.ax.plot(
#                 chart_labels,
#                 values,
#                 marker="o",
#                 label=result.task_names[task_id]
#             )
#
#         self.ax.set_ylabel(
#             self.localizer.t("tabs.charts.line_chart_tab.chart.ylabel_hours"),
#             color=self.theme_cols.foreground
#         )
#         self.ax.set_xlabel(
#             localised_granularity.capitalize(),
#             color=self.theme_cols.foreground
#         )
#
#         self.ax.set_title(
#             self.localizer.t(
#                 "tabs.charts.line_chart_tab.chart.title",
#                 period_type=localised_period.capitalize(),
#                 granularity=localised_granularity
#             ),
#             color=self.theme_cols.foreground
#         )
#
#         self.ax.tick_params(
#             axis="x",
#             rotation=45
#         )
#
#         if self.period_selector.show_legend():
#             self.ax.legend()
#
#         self.figure.tight_layout()
#         self.canvas.draw()
#
#     def refresh_language(self):
#         self.period_selector.refresh_language()
#         self.refresh_chart()
#
#     def apply_theme(self, theme_cols: ChartThemeColours):
#         self.theme_cols = theme_cols
#         background = theme_cols.background
#         foreground = theme_cols.foreground
#
#         self.figure.patch.set_facecolor(background)
#         self.ax.set_facecolor(background)
#
#         self.ax.tick_params(
#             colors=foreground,
#             labelcolor=foreground,
#         )
#
#         self.ax.xaxis.label.set_color(foreground)
#         self.ax.yaxis.label.set_color(foreground)
#         self.ax.title.set_color(foreground)
#
#         for spine in self.ax.spines.values():
#             spine.set_color(foreground)
#
#         for text in self.ax.texts:
#             text.set_color(foreground)
#
#         self.refresh_chart()