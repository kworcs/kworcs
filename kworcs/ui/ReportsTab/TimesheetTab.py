import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.stateful_services.PeriodManager import PeriodManager
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from kworcs.ui.ReportsTab.DailyOverviewService import DailyOverviewService
from kworcs.ui.lib.PeriodSelectorWidget import PeriodSelectorWidget
from kworcs.ui.ReportsTab.DailyOverviewPanel import DailyOverviewPanel


class TimesheetTab(ttk.Frame):

    PERIOD_TYPES = ["week", "month", "quarter", "year"]
    GRANULARITIES = ["day", "week", "month", "year"]

    def __init__(
            self,
            parent,
            localizer: AppLocalizer,
            metrics_repo: MetricsRepo,
            date_manager: PeriodManager,
            daily_overview_service: DailyOverviewService
    ):
        super().__init__(parent)

        self.localizer = localizer
        self.metrics_repo = metrics_repo
        self.date_manager = date_manager
        self.daily_overview_service = daily_overview_service

        self.period_selector = PeriodSelectorWidget(
            self,
            self.localizer,
            self.date_manager,
            self.PERIOD_TYPES,
            on_change=self.refresh,
            no_legend=True
        )

        self.font = tkfont.nametofont("TkDefaultFont")

        #
        # Content
        #

        content_pane = ttk.PanedWindow(
            self,
            orient="horizontal"
        )
        content_pane.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 5)
        )

        #
        # Table
        #

        table_frame = ttk.Frame(content_pane)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=("period", "hours"),
            show="headings",
            selectmode="browse",
            yscrollcommand=scrollbar.set
        )

        scrollbar.config(
            command=self.tree.yview
        )

        granularity_localised, _ = (
            self.period_selector.get_granularity_localised_and_english()
        )

        self.tree.heading(
            "period",
            text=granularity_localised
        )

        self.tree.heading(
            "hours",
            text=self.localizer.t("periods.units.hours")
        )

        self.tree.column(
            "period",
            anchor="w",
            stretch=False
        )

        self.tree.column(
            "hours",
            anchor="w",
            stretch=False
        )

        self.tree.tag_configure(
            "total",
            font=(
                self.font.cget("family"),
                self.font.cget("size"),
                "bold"
            )
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        #
        # Daily overview
        #

        self.daily_overview_panel = DailyOverviewPanel(
            content_pane,
            self.localizer,
            self.daily_overview_service
        )

        content_pane.add(
            table_frame,
            weight=1
        )

        content_pane.add(
            self.daily_overview_panel,
            weight=2
        )

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.tree_selection_changed
        )

        #
        # Reference
        #

        self.reference_var = tk.StringVar()

        reference_frame = ttk.Frame(self)

        reference_frame.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        ttk.Label(
            reference_frame,
            textvariable=self.reference_var
        ).pack(
            anchor="w"
        )

        #
        # Treeview row -> period ID
        #
        # Treeview item IDs are deliberately used as the mapping key.
        # The TOTAL row is not entered into this mapping.
        #

        self.tree_period_ids = {}

    def refresh(self):
        if not self.period_selector.dates_var.get():
            return

        self.tree.delete(
            *self.tree.get_children()
        )

        self.tree_period_ids.clear()

        localised_period, english_period = (
            self.period_selector.get_range_localised_and_english()
        )

        localised_granularity, english_granularity = (
            self.period_selector.get_granularity_localised_and_english()
        )

        self.tree.heading(
            "period",
            text=localised_granularity
        )

        total_duration_series = self.metrics_repo.get_total_duration_series(
            english_period,
            self.period_selector.get_selected_period_id(),
            english_granularity
        )

        total = 0

        period_width = self.font.measure(
            localised_granularity.capitalize()
        )

        hours_width = self.font.measure(
            self.localizer.t("periods.units.hours")
        )

        for item in total_duration_series.items:
            hours = item.duration_hours
            label = item.label

            total += hours

            hours_text = f"{hours:.1f}"

            period_width = max(
                period_width,
                self.font.measure(label)
            )

            hours_width = max(
                hours_width,
                self.font.measure(hours_text)
            )

            item_id = self.tree.insert(
                "",
                "end",
                values=(label, hours_text)
            )

            self.tree_period_ids[item_id] = item.period_id

        # for label, hours in zip(result.labels, result.values):
        #
        #     total += hours
        #
        #     hours_text = f"{hours:.1f}"
        #
        #     period_width = max(
        #         period_width,
        #         self.font.measure(label)
        #     )
        #
        #     hours_width = max(
        #         hours_width,
        #         self.font.measure(hours_text)
        #     )
        #
        #     item_id = self.tree.insert(
        #         "",
        #         "end",
        #         values=(label, hours_text)
        #     )
        #
        #     #
        #     # Daily rows correspond directly to PeriodSelectorWidget's
        #     # period_lookup, whose keys are the displayed labels.
        #     #
        #
        #     if english_granularity == "day":
        #         day_period_id = self.period_selector.period_lookup.get(label)
        #
        #         if day_period_id is not None:
        #             self.tree_period_ids[item_id] = day_period_id

        total_text = f"{total:.1f}"

        i18n_total_string = (
            self.localizer
            .t("tabs.reports.timesheet_tab.vocab.total")
            .upper()
        )

        period_width = max(
            period_width,
            self.font.measure(i18n_total_string)
        )

        hours_width = max(
            hours_width,
            self.font.measure(total_text)
        )

        self.tree.insert(
            "",
            "end",
            values=(i18n_total_string, total_text),
            tags=("total",)
        )

        padding = 25

        self.tree.column(
            "period",
            width=period_width + padding,
            stretch=False
        )

        self.tree.column(
            "hours",
            width=hours_width + padding,
            stretch=False
        )

        i18n_entries = self.localizer.t(
            "tabs.reports.timesheet_tab.vocab.entries"
        )

        i18n_total = self.localizer.t(
            "tabs.reports.timesheet_tab.vocab.total"
        )

        i18n_hours = self.localizer.t(
            "tabs.reports.timesheet_tab.vocab.hours"
        )

        self.reference_var.set(
            f"{len(total_duration_series.items)} {i18n_entries}    "
            f"{i18n_total}: {total:.1f} {i18n_hours}"
        )

        # self.reference_var.set(
        #     f"{len(total_duration_series.labels)} {i18n_entries}    "
        #     f"{i18n_total}: {total:.1f} {i18n_hours}"
        # )

        #
        # Only daily granularity has a daily overview.
        #

        if english_granularity != "day":
            self.daily_overview_panel.clear()

    def tree_selection_changed(self, event=None):
        #
        # A daily report only makes sense when the table is showing days.
        #

        _, english_granularity = (
            self.period_selector.get_granularity_localised_and_english()
        )

        if english_granularity != "day":
            return

        selection = self.tree.selection()

        if not selection:
            return

        item_id = selection[0]

        period_id = self.tree_period_ids.get(item_id)

        #
        # This also excludes the TOTAL row.
        #

        if period_id is None:
            return

        self.daily_overview_panel.show_daily_overview(
            period_id
        )

    def refresh_language(self):

        granularity_localised, _ = (
            self.period_selector.get_granularity_localised_and_english()
        )

        self.tree.heading(
            "period",
            text=granularity_localised
        )

        self.tree.heading(
            "hours",
            text=self.localizer.t("periods.units.hours")
        )

        self.period_selector.refresh_language()

        self.daily_overview_panel.refresh_language()

        self.refresh()



# import tkinter as tk
# import tkinter.font as tkfont
# from tkinter import ttk
#
# from kworcs.application.i18n.Localizer import AppLocalizer
# from kworcs.domain.stateful_services.PeriodManager import PeriodManager
# from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
# from kworcs.ui.widgets.PeriodSelectorWidget import PeriodSelectorWidget
#
#
# class TimesheetTab(ttk.Frame):
#
#     PERIOD_TYPES = [ "week", "month", "quarter", "year" ]
#     GRANULARITIES = [ "day", "week", "month", "year" ]
#
#     def __init__(
#             self,
#             parent,
#             localizer : AppLocalizer,
#             metrics_repo: MetricsRepo,
#             date_manager: PeriodManager,
#     ):
#         super().__init__(parent)
#         self.localizer = localizer
#         self.metrics_repo = metrics_repo
#         self.date_manager = date_manager
#
#         self.period_selector = PeriodSelectorWidget(
#             self,
#             self.localizer,
#             self.date_manager,
#             self.PERIOD_TYPES,
#             on_change=self.refresh,
#             no_legend = True
#         )
#
#         self.font = tkfont.nametofont("TkDefaultFont")
#
#         #
#         # Table
#         #
#
#         table_frame = ttk.Frame(self)
#         table_frame.pack( fill="both", expand=True, padx=10, pady=(0, 5) )
#         scrollbar = ttk.Scrollbar( table_frame, orient="vertical" )
#         self.tree = ttk.Treeview(
#             table_frame, columns=("period", "hours"),
#             show="headings", selectmode="browse", yscrollcommand=scrollbar.set
#         )
#         scrollbar.config( command=self.tree.yview )
#
#         granularity_localised, granularity_english = self.period_selector.get_granularity_localised_and_english()
#         self.tree.heading(
#             "period",
#             text=granularity_localised
#         )
#         self.tree.heading(
#             "hours",
#             text=self.localizer.t("periods.units.hours")
#         )
#
#         self.tree.column( "period", anchor="w", stretch=False )
#         self.tree.column( "hours", anchor="w", stretch=False )
#         self.tree.tag_configure( "total", font=( self.font.cget("family"), self.font.cget("size"), "bold" ) )
#         self.tree.pack( side="left", fill="both", expand=True )
#         scrollbar.pack( side="right", fill="y" )
#
#         #
#         # Reference
#         #
#
#         self.reference_var = tk.StringVar()
#
#         reference_frame = ttk.Frame(self)
#         reference_frame.pack( fill="x", padx=10, pady=(0, 10) )
#
#         ttk.Label( reference_frame, textvariable=self.reference_var ).pack( anchor="w" )
#
#     def refresh(self):
#         if not self.period_selector.dates_var.get(): return
#         self.tree.delete( *self.tree.get_children() )
#         localised_period, english_period = self.period_selector.get_range_localised_and_english()
#         localised_granularity, english_granularity = self.period_selector.get_granularity_localised_and_english()
#         self.tree.heading( "period", text= localised_granularity)
#         result = self.metrics_repo.get_total_duration_series(
#             english_period,
#             self.period_selector.get_selected_period_id(),
#             english_granularity
#         )
#         total = 0
#         period_width = self.font.measure( localised_granularity.capitalize() )
#         hours_width = self.font.measure( self.localizer.t("periods.units.hours") )
#         for label, hours in zip( result.labels, result.values ):
#             total += hours
#             hours_text = f"{hours:.1f}"
#             period_width = max( period_width, self.font.measure(label) )
#             hours_width = max( hours_width, self.font.measure(hours_text) )
#             self.tree.insert( "", "end",
#                 values=( label, hours_text )
#             )
#         total_text = f"{total:.1f}"
#         i18n_total_string = self.localizer.t("tabs.reports.timesheet_tab.vocab.total").upper()
#         period_width = max( period_width, self.font.measure(i18n_total_string) )
#         hours_width = max( hours_width, self.font.measure(total_text) )
#         self.tree.insert( "", "end",
#             values=( i18n_total_string, total_text ),
#             tags=("total",)
#         )
#         padding = 25
#         self.tree.column( "period", width=period_width + padding, stretch=False )
#         self.tree.column( "hours", width=hours_width + padding, stretch=False )
#         i18n_entries = self.localizer.t("tabs.reports.timesheet_tab.vocab.entries")
#         i18n_total = self.localizer.t("tabs.reports.timesheet_tab.vocab.total")
#         i18n_hours = self.localizer.t("tabs.reports.timesheet_tab.vocab.hours")
#         self.reference_var.set(
#             f"{len(result.labels)} {i18n_entries}    {i18n_total}: {total:.1f} {i18n_hours}"
#         )
#
#     def refresh_language(self):
#
#         granularity_localised, granularity_english = self.period_selector.get_granularity_localised_and_english()
#
#         self.tree.heading(
#             "period",
#             text=granularity_localised
#         )
#         self.tree.heading(
#             "hours",
#             text=self.localizer.t("periods.units.hours")
#         )
#
#         self.period_selector.refresh_language()
#         self.refresh()
