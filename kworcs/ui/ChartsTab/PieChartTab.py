from dataclasses import dataclass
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


# ----------------------------------------------------------------------
# DTOs
# ----------------------------------------------------------------------

@dataclass(frozen=True)
class TaskDurationDistributionItemDto:
    task_id: int
    task_name: str
    duration_ms: int


@dataclass(frozen=True)
class PieChartSliceDto:
    label: str
    value: float


@dataclass(frozen=True)
class PieChartDto:
    slices: list[PieChartSliceDto]


# ----------------------------------------------------------------------
# Visualization Adapter
# ----------------------------------------------------------------------

def distribution_to_pie_chart(
    items: list[TaskDurationDistributionItemDto],
) -> PieChartDto:
    return PieChartDto(
        slices=[
            PieChartSliceDto(
                label=item.task_name,
                value=item.duration_ms,
            )
            for item in items
        ]
    )


# ----------------------------------------------------------------------
# Pie Chart
# ----------------------------------------------------------------------

class PieChartTab(ttk.Frame):

    PERIOD_TYPES = [
        "day",
        "week",
        "month",
        "quarter",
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
        theme_mgr: ThemeMgr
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
            no_granularity=True,
            no_legend=True,
        )

        self._create_figure()

    # ------------------------------------------------------------------
    # Figure
    # ------------------------------------------------------------------

    def _create_figure(self):
        self.figure = Figure(
            figsize=(6, 6),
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
        localised_range, english_range = (
            self.period_selector.get_range_localised_and_english()
        )

        period_id = self.period_selector.get_selected_period_id()
        selected_domain_id = self.app_query.get_selected_domain_id()
        distribution = self.metrics_repo.get_task_duration_distribution(
            english_range,
            period_id,
            selected_domain_id
        )

        pie_chart = distribution_to_pie_chart(distribution)

        labels, values = self._extract_chart_data(pie_chart)

        self.ax.clear()

        total_ms = sum(values)

        if total_ms == 0:
            self._display_no_data()
            self.canvas.draw()
            return

        self._draw_pie_chart(
            labels=labels,
            values=values,
            total_ms=total_ms,
        )

        self._configure_title(
            localised_range=localised_range,
            total_ms=total_ms,
        )

        self.canvas.draw()

    def _extract_chart_data(
        self,
        pie_chart: PieChartDto,
    ) -> tuple[list[str], list[float]]:
        labels = [
            slice_.label
            for slice_ in pie_chart.slices
        ]

        values = [
            slice_.value
            for slice_ in pie_chart.slices
        ]

        return labels, values

    def _draw_pie_chart(
        self,
        labels: list[str],
        values: list[float],
        total_ms: float,
    ):
        if self.theme_cols is None:
            self.theme_cols = self.theme_mgr.get_chart_theme()
        self.ax.pie(
            values,
            labels=labels,
            autopct=self._create_duration_formatter(total_ms),
            textprops={
                "color": self.theme_cols.foreground,
            },
        )

    def _create_duration_formatter(self, total_ms: float):
        def format_duration(pct: float) -> str:
            value_ms = pct / 100 * total_ms

            total_minutes = round(
                value_ms / (1000 * 60)
            )

            hours = total_minutes // 60
            minutes = total_minutes % 60

            return (
                f"{hours}h {minutes}m\n"
                f"({pct:.1f}%)"
            )

        return format_duration

    def _configure_title(
        self,
        localised_range: str,
        total_ms: float,
    ):
        total_hours, total_minutes = self._duration_to_hours_minutes(
            total_ms
        )

        self.ax.set_title(
            self.localizer.t(
                "tabs.charts.pie_chart_tab.title",
                period_type=localised_range.capitalize(),
                date=self.period_selector.dates_var.get(),
                total_hours=total_hours,
                total_minutes=total_minutes,
            ),
            color=self.theme_cols.foreground,
        )

    @staticmethod
    def _duration_to_hours_minutes(
        duration_ms: float,
    ) -> tuple[int, int]:
        total_minutes = int(
            duration_ms // (1000 * 60)
        )

        hours = total_minutes // 60
        minutes = total_minutes % 60

        return hours, minutes

    def _display_no_data(self):
        self.ax.text(
            0.5,
            0.5,
            self.localizer.t(
                "tabs.charts.common.no_data"
            ),
            ha="center",
            va="center",
            fontsize=14,
            transform=self.ax.transAxes,
            color=self.theme_cols.foreground,
        )

        self.ax.set_xticks([])
        self.ax.set_yticks([])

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

# from dataclasses import dataclass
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
# # =========================
# # DTOs
# # =========================
#
# @dataclass(frozen=True)
# class TaskDurationDistributionItemDto:
#     task_id: int
#     task_name: str
#     duration_ms: int
#
#
# @dataclass(frozen=True)
# class PieChartSliceDto:
#     label: str
#     value: float
#
#
# @dataclass(frozen=True)
# class PieChartDto:
#     slices: list[PieChartSliceDto]
#
# # =========================
# # Visualization Adapter
# # =========================
#
# def distribution_to_pie_chart(
#     items: list[TaskDurationDistributionItemDto]
# ) -> PieChartDto:
#
#     return PieChartDto(
#         slices=[
#             PieChartSliceDto(
#                 label=i.task_name,
#                 value=i.duration_ms
#             )
#             for i in items
#         ]
#     )
#
# class PieChartTab(ttk.Frame):
#
#     PERIOD_TYPES = [ "day", "week", "month", "quarter", "year" ]
#
#     DATES_LIST = []
#
#     period_lookup = {}
#
#     def __init__(self,
#                 parent,
#                 localizer : AppLocalizer,
#                  metrics_repo: MetricsRepo,
#                  date_manager : PeriodManager,
#                  period_repo : PeriodRepo):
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
#             on_change=self.refresh_chart,
#             no_granularity = True,
#             no_legend = True
#         )
#
#         self.DATES_LIST = date_manager.get_start_dates_by_period_type("day")
#
#         self.periods = None
#         self.labels = None
#         self.period_ids = None
#         self.period_lookup = {}
#
#         # -------------------------
#         # Matplotlib Figure
#         # -------------------------
#
#         self.figure = Figure(
#             figsize=(6, 6),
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
#         self.canvas_widget = self.canvas.get_tk_widget()
#
#         self.canvas_widget.pack(
#             fill="both",
#             expand=True,
#             padx=10,
#             pady=10
#         )
#
#     def refresh_chart(self):
#         localised_range, english_range = self.period_selector.get_range_localised_and_english()
#         period_id = self.period_selector.get_selected_period_id()
#         distribution = self.metrics_repo.get_task_duration_distribution(english_range,period_id)
#         pie_chart = distribution_to_pie_chart(distribution)
#
#         labels = [
#             s.label
#             for s in pie_chart.slices
#         ]
#
#         values = [
#             s.value
#             for s in pie_chart.slices
#         ]
#
#         total_ms = sum(values)
#
#         total_minutes = total_ms // (1000 * 60)
#         total_hours = total_minutes // 60
#         total_minutes = total_minutes % 60
#
#         match self.period_selector.range_var_localised.get():
#             case "day": avg_ms = total_ms
#             case "week": avg_ms = total_ms / 7
#             case "month": avg_ms = total_ms / 30.5
#             case "quarter": avg_ms = total_ms / (30.5 * 4)
#             case "year": avg_ms = total_ms / (365)
#         # to calculate averages you can create period and metrics joins to find the number of weekdays in the month / quarter / year
#
#         # Clear previous chart
#         self.ax.clear()
#
#         # Draw pie chart
#         #self.ax.pie( values, labels=labels, autopct='%1.1f%%' )
#
#         total_ms = sum(values)
#
#         def format_duration(pct):
#             value_ms = pct / 100 * total_ms
#
#             total_minutes = round(value_ms / (1000 * 60))
#             hours = total_minutes // 60
#             minutes = total_minutes % 60
#
#             return f"{hours}h {minutes}m\n({pct:.1f}%"
#
#         if total_ms == 0:
#             self.ax.text(
#                 0.5,
#                 0.5,
#                 self.localizer.t("tabs.charts.common.no_data"),
#                 ha="center",
#                 va="center",
#                 fontsize=14,
#                 transform=self.ax.transAxes,
#                 color=self.theme_cols.foreground
#             )
#             self.ax.set_xticks([])
#             self.ax.set_yticks([])
#             self.canvas.draw()
#             return
#
#         self.ax.pie(
#             values,
#             labels=labels,
#             autopct=format_duration,
#             textprops={
#                 "color": self.theme_cols.foreground,
#             }
#         )
#
#
#         self.ax.set_title(
#             self.localizer.t("tabs.charts.pie_chart_tab.title",
#                              period_type=localised_range.capitalize(),
#                              date=self.period_selector.dates_var.get(),
#                              total_hours=total_hours,
#                              total_minutes=total_minutes
#                              ),
#             color=self.theme_cols.foreground
#         )
#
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
