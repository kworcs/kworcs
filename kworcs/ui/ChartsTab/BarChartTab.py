import logging

import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
from tkinter import ttk

import numpy as np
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
from kworcs.ui.ChartsTab.parse_period_label import parse_period_label
from kworcs.ui.lib.PeriodSelectorWidget import PeriodSelectorWidget


class BarChartTab(ttk.Frame):

    PERIOD_TYPES = ["week", "month", "quarter", "year"]
    GRANULARITIES = ["day", "week", "month", "year"]

    BAR_WIDTHS = {
        "day": 0.8,
        "week": 6.5,
        "month": 28,
        "quarter": 85,
        "year": 365,
    }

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

        self.logger = logging.getLogger(__name__)

        self.localizer = localizer
        self.metrics_repo = metrics_repo
        self.date_manager = date_manager
        self.period_repo = period_repo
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

        self.tooltip = None
        self.background = None
        self.last_hovered = None
        self.bar_info = []

    # ------------------------------------------------------------------
    # Figure
    # ------------------------------------------------------------------

    def _create_figure(self):
        self.figure = Figure(figsize=(8, 5), dpi=100)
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

        self.canvas.mpl_connect(
            "motion_notify_event",
            self.on_mouse_move,
        )

    # ------------------------------------------------------------------
    # Chart refresh
    # ------------------------------------------------------------------

    def refresh_chart(self):
        if not self.period_selector.dates_var.get():
            return

        self._reset_chart_state()

        localised_period, english_period = (
            self.period_selector.get_range_localised_and_english()
        )

        localised_granularity, english_granularity = (
            self.period_selector.get_granularity_localised_and_english()
        )

        period_id = self.period_selector.get_selected_period_id()
        selected_domain_id = self.app_query.get_selected_domain_id()

        self.logger.debug(
            "CHART: period_type=%s, period_id=%s, granularity=%s",
            english_period,
            period_id,
            english_granularity,
        )

        result = self.metrics_repo.get_duration_series(
            period_type=english_period,
            period_id=period_id,
            granularity=english_granularity,
            domain_id = selected_domain_id
        )

        chart_labels = self._parse_chart_labels(
            result.labels,
            english_granularity,
        )

        self.ax.clear()

        self._configure_x_axis(english_granularity)

        self._draw_bars(
            result,
            chart_labels,
            english_granularity,
        )

        self._configure_chart_text(
            localised_period,
            localised_granularity,
        )

        self._configure_chart_layout()

        self._create_tooltip()

        self.canvas.draw()

        self.background = self.canvas.copy_from_bbox(
            self.ax.bbox
        )

    # ------------------------------------------------------------------
    # Data / bar construction
    # ------------------------------------------------------------------

    def _parse_chart_labels(self, labels, granularity):
        labels = [
            parse_period_label(label, granularity)
            for label in labels
        ]

        return mdates.date2num(labels)

    def _draw_bars(
        self,
        result,
        chart_labels,
        granularity,
    ):
        bar_width = self.BAR_WIDTHS[granularity]
        bottom = np.zeros(len(result.labels))

        task_totals = {
            task_id: sum(values)
            for task_id, values in result.task_series.items()
        }

        ordered_task_ids = sorted(
            task_totals,
            key=task_totals.get,
            reverse=True,
        )

        self.ax.set_autoscale_on(False)

        for task_id in ordered_task_ids:
            values = np.asarray(
                result.task_series[task_id],
                dtype=float,
            )

            mask = values > 0

            if not np.any(mask):
                continue

            bars = self.ax.bar(
                chart_labels[mask],
                values[mask],
                width=bar_width,
                bottom=bottom[mask],
                label=result.task_names[task_id],
            )

            visible_indices = np.where(mask)[0]

            for rect, index in zip(bars, visible_indices):
                self.bar_info.append(
                    (
                        rect,
                        result.task_names[task_id],
                        values[index],
                        result.labels[index],
                    )
                )

            bottom[mask] += values[mask]

        self.ax.set_autoscale_on(True)
        self.ax.autoscale_view()

    # ------------------------------------------------------------------
    # Axis configuration
    # ------------------------------------------------------------------

    def _configure_x_axis(self, granularity):

        match granularity:

            case "day":
                self.ax.xaxis.set_major_locator(
                    mdates.AutoDateLocator()
                )
                self.ax.xaxis.set_major_formatter(
                    mdates.ConciseDateFormatter(
                        self.ax.xaxis.get_major_locator()
                    )
                )

            case "week":
                self.ax.xaxis.set_major_locator(
                    mdates.WeekdayLocator(
                        byweekday=mdates.MO
                    )
                )
                self.ax.xaxis.set_major_formatter(
                    mdates.DateFormatter("W%V")
                )

            case "month":
                self.ax.xaxis.set_major_locator(
                    mdates.MonthLocator()
                )
                self.ax.xaxis.set_major_formatter(
                    mdates.DateFormatter("%b %Y")
                )

            case "quarter":
                self.ax.xaxis.set_major_locator(
                    mdates.MonthLocator(
                        bymonth=[1, 4, 7, 10]
                    )
                )
                self.ax.xaxis.set_major_formatter(
                    FuncFormatter(self._format_quarter)
                )

            case "year":
                self.ax.xaxis.set_major_locator(
                    mdates.YearLocator()
                )
                self.ax.xaxis.set_major_formatter(
                    mdates.DateFormatter("%Y")
                )

    @staticmethod
    def _format_quarter(x, pos=None):
        dt = mdates.num2date(x)
        quarter = ((dt.month - 1) // 3) + 1
        return f"Q{quarter} {dt.year}"

    # ------------------------------------------------------------------
    # Chart text / layout
    # ------------------------------------------------------------------

    def _configure_chart_text(
        self,
        localised_period,
        localised_granularity,
    ):
        if self.theme_cols is None:
            self.theme_cols = self.theme_mgr.get_chart_theme()

        foreground = self.theme_cols.foreground

        self.ax.set_ylabel(
            self.localizer.t(
                "tabs.charts.bar_chart_tab.chart.ylabel_hours"
            ),
            color=foreground,
        )

        self.ax.set_xlabel(
            localised_granularity.capitalize(),
            color=foreground,
        )

        self.ax.set_title(
            self.localizer.t(
                "tabs.charts.bar_chart_tab.chart.title",
                period_type=localised_period.capitalize(),
                granularity=localised_granularity,
            ),
            color=foreground,
        )

    def _configure_chart_layout(self):
        self.ax.margins(x=0.02)

        self.ax.tick_params(
            axis="x",
            rotation=45,
        )

        if self.period_selector.show_legend():
            self.ax.legend()

        self.figure.tight_layout()

    # ------------------------------------------------------------------
    # Tooltip
    # ------------------------------------------------------------------

    def _create_tooltip(self):
        self.tooltip = self.ax.annotate(
            "",
            xy=(0, 0),
            xytext=(10, 10),
            textcoords="offset points",
            bbox=dict(
                boxstyle="round",
                fc="lightyellow",
            ),
        )

        self.tooltip.set_visible(False)

    def _reset_chart_state(self):
        self.bar_info.clear()
        self.last_hovered = None
        self.tooltip = None
        self.background = None

    def on_mouse_move(self, event):

        if self.background is None or self.tooltip is None:
            return

        if event.inaxes != self.ax:
            self._hide_tooltip()
            return

        for rect, task_name, hours, label in self.bar_info:

            if not rect.contains(event)[0]:
                continue

            if rect is self.last_hovered:
                return

            self.last_hovered = rect

            self.tooltip.xy = (
                rect.get_x() + rect.get_width() / 2,
                rect.get_y() + rect.get_height(),
            )

            self.tooltip.set_text(
                f"{label}\n"
                f"{task_name}\n"
                f"{hours:.1f}h"
            )

            if not self.tooltip.get_visible():
                self.tooltip.set_visible(True)

            self.canvas.restore_region(self.background)
            self.ax.draw_artist(self.tooltip)
            self.canvas.blit(self.ax.bbox)

            return

        self._hide_tooltip()

    def _hide_tooltip(self):
        if self.tooltip is not None and self.tooltip.get_visible():
            self.tooltip.set_visible(False)

            if self.background is not None:
                self.canvas.restore_region(self.background)
                self.canvas.blit(self.ax.bbox)

        self.last_hovered = None

    # ------------------------------------------------------------------
    # Language / theme
    # ------------------------------------------------------------------

    def refresh_language(self):
        self.period_selector.refresh_language()
        self.refresh_chart()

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

        for spine in self.ax.spines.values():
            spine.set_color(foreground)

        self.refresh_chart()

    def handle_theme_changed(self, event: ThemeChanged):
        self.apply_theme(event.theme_cols)

# import matplotlib.dates as mdates
# from matplotlib.ticker import FuncFormatter
# from matplotlib import pyplot as plt
#
# from tkinter import ttk
#
# import numpy as np
# from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# from matplotlib.figure import Figure
#
# from kworcs.application.dto.ChartThemeColours import ChartThemeColours
# from kworcs.application.i18n.Localizer import AppLocalizer
# from kworcs.domain.stateful_services.PeriodManager import PeriodManager
# from kworcs.infrastructure.db.repositories.MetricsRepo import MetricsRepo
# from kworcs.infrastructure.db.repositories.PeriodRepo import PeriodRepo
# from kworcs.ui.Tkinter.Tabs.Charts.parse_period_label import parse_period_label
# from kworcs.ui.Tkinter.widgets.PeriodSelectorWidget import PeriodSelectorWidget
#
#
# class BarChartTab(ttk.Frame):
#     PERIOD_TYPES = ["week", "month", "quarter", "year"]
#     GRANULARITIES = ["day", "week", "month", "year"]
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
#             self.localizer ,
#             self.date_manager,
#             self.PERIOD_TYPES,
#             on_change=self.refresh_chart
#         )
#
#         #
#         # Figure
#         #
#
#         self.figure = Figure( figsize=(8, 5), dpi=100 )
#         self.ax = self.figure.add_subplot(111)
#         self.canvas = FigureCanvasTkAgg( self.figure, master=self )
#         self.canvas.get_tk_widget().pack( fill="both", expand=True, padx=10, pady=10 )
#         self.canvas.mpl_connect( "motion_notify_event", self.on_mouse_move )
#
#         self.tooltip = None
#         self.background = None
#         self.last_hovered = None
#         self.bar_info = []
#
#     def on_mouse_move(self, event):
#
#         if self.background is None or self.tooltip is None: return
#
#         if event.inaxes != self.ax:
#             if self.tooltip.get_visible():
#                 self.tooltip.set_visible(False)
#                 self.canvas.restore_region(self.background)
#                 self.canvas.blit(self.ax.bbox)
#             self.last_hovered = None
#             return
#
#         for rect, task_name, hours, label in self.bar_info:
#             if not rect.contains(event)[0]: continue
#             if rect is self.last_hovered: return
#             self.last_hovered = rect
#             self.tooltip.xy = (
#                 rect.get_x() + rect.get_width() / 2,
#                 rect.get_y() + rect.get_height()
#             )
#
#             self.tooltip.set_text(
#                 f"{label}\n{task_name}\n{hours:.1f}h"
#             )
#
#             if not self.tooltip.get_visible(): self.tooltip.set_visible(True)
#
#             self.canvas.restore_region(self.background)
#             self.ax.draw_artist(self.tooltip)
#             self.canvas.blit(self.ax.bbox)
#
#             return
#
#         if self.tooltip.get_visible():
#             self.tooltip.set_visible(False)
#             self.canvas.restore_region(self.background)
#             self.canvas.blit(self.ax.bbox)
#
#         self.last_hovered = None
#
#     def refresh_chart(self):
#
#         if not self.period_selector.dates_var.get(): return
#
#         self.bar_info.clear()
#         self.last_hovered = None
#
#         localised_period, english_period = self.period_selector.get_range_localised_and_english()
#         localised_granularity, english_granularity = self.period_selector.get_granularity_localised_and_english()
#         period_id = self.period_selector.get_selected_period_id()
#
#         result = self.metrics_repo.get_duration_series(
#             period_type=english_period,
#             period_id=period_id,
#             granularity=english_granularity
#         )
#
#         chart_labels = [
#             parse_period_label(label, english_granularity)
#             for label in result.labels
#         ]
#
#         chart_labels = mdates.date2num(chart_labels)
#
#         self.ax.clear()
#
#         def quarter_formatter(x, pos=None):
#             dt = mdates.num2date(x)
#             quarter = ((dt.month - 1) // 3) + 1
#             return f"Q{quarter} {dt.year}"
#
#         match english_granularity:
#             case "day":
#                 self.ax.xaxis.set_major_locator(
#                     mdates.AutoDateLocator()
#                 )
#                 self.ax.xaxis.set_major_formatter(
#                     mdates.ConciseDateFormatter(
#                         self.ax.xaxis.get_major_locator()
#                     )
#                 )
#             case "week":
#                 self.ax.xaxis.set_major_locator(
#                     mdates.WeekdayLocator(byweekday=mdates.MO)
#                 )
#                 self.ax.xaxis.set_major_formatter(
#                     mdates.DateFormatter("W%V")
#                 )
#             case "month":
#                 self.ax.xaxis.set_major_locator(mdates.MonthLocator())
#                 self.ax.xaxis.set_major_formatter(
#                     mdates.DateFormatter("%b %Y")
#                 )
#             case "quarter":
#                 self.ax.xaxis.set_major_locator(
#                     mdates.MonthLocator(bymonth=[1, 4, 7, 10])
#                 )
#                 self.ax.xaxis.set_major_formatter(
#                     FuncFormatter(quarter_formatter)
#                 )
#             case "year":
#                 self.ax.xaxis.set_major_locator(mdates.YearLocator())
#                 self.ax.xaxis.set_major_formatter(
#                     mdates.DateFormatter("%Y")
#                 )
#
#         bar_width = {
#             "day": 0.8,
#             "week": 6.5,
#             "month": 28,
#             "quarter": 85,
#             "year": 365,
#         }[english_granularity]
#
#         bottom = np.zeros(len(result.labels))
#
#         task_totals = {
#             task_id: sum(values)
#             for task_id, values in result.task_series.items()
#         }
#
#         ordered_task_ids = sorted(
#             task_totals,
#             key=task_totals.get,
#             reverse=True
#         )
#
#         self.ax.set_autoscale_on(False)
#
#         # VARIANT 3: more aggressive optimisation
#         for task_id in ordered_task_ids:
#
#             values = np.asarray(
#                 result.task_series[task_id],
#                 dtype=float
#             )
#
#             mask = values > 0
#
#             if not np.any(mask):
#                 continue
#
#             bars = self.ax.bar(
#                 np.asarray(chart_labels)[mask],
#                 values[mask],
#                 width=bar_width,
#                 bottom=bottom[mask],
#                 label=result.task_names[task_id]
#             )
#
#             visible_indices = np.where(mask)[0]
#
#             for rect, i in zip(bars, visible_indices):
#                 self.bar_info.append(
#                     (
#                         rect,
#                         result.task_names[task_id],
#                         values[i],
#                         result.labels[i]
#                     )
#                 )
#
#             bottom[mask] += values[mask]
#
#         self.ax.set_autoscale_on(True)
#         self.ax.autoscale_view()
#
#         self.ax.set_ylabel(
#             self.localizer.t("tabs.charts.bar_chart_tab.chart.ylabel_hours"),
#             color=self.theme_cols.foreground
#         )
#         self.ax.set_xlabel(
#             localised_granularity.capitalize(),
#             color=self.theme_cols.foreground
#         )
#
#         self.ax.set_title(
#             self.localizer.t(
#                 "tabs.charts.bar_chart_tab.chart.title",
#                 period_type=localised_period.capitalize(),
#                 granularity=localised_granularity
#             ), color=self.theme_cols.foreground
#         )
#
#         self.ax.margins(x=0.02)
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
#         self.tooltip = self.ax.annotate(
#             "",
#             xy=(0, 0),
#             xytext=(10, 10),
#             textcoords="offset points",
#             bbox=dict(boxstyle="round", fc="lightyellow")
#         )
#
#         self.tooltip.set_visible(False)
#
#         self.background = self.canvas.copy_from_bbox(self.ax.bbox)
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
#         self.ax.set_title("My Chart", color=foreground)
#         self.ax.set_xlabel("Date", color=foreground)
#         self.ax.set_ylabel("Time", color=foreground)
#
#         self.figure.patch.set_facecolor(background)
#         self.ax.set_facecolor(background)
#
#         self.ax.tick_params(
#             colors=foreground,
#             labelcolor=foreground,
#         )
#
#         plt.setp(
#             self.ax.get_xticklabels(),
#             color=foreground,
#         )
#
#         plt.setp(
#             self.ax.get_yticklabels(),
#             color=foreground,
#         )
#
#         plt.setp(
#             self.ax.xaxis.label,
#             color=foreground,
#         )
#
#         plt.setp(
#             self.ax.yaxis.label,
#             color=foreground,
#         )
#
#         plt.setp(
#             self.ax.title,
#             color=foreground,
#         )
#
#         for spine in self.ax.spines.values():
#             spine.set_color(foreground)
#
#         self.refresh_chart()
