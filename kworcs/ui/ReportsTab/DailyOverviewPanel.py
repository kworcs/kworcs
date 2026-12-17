import datetime
import tkinter as tk
from tkinter import ttk

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.ui.ReportsTab.DailyOverview import DailyOverview
from kworcs.ui.ReportsTab.DailyOverviewService import DailyOverviewService


class DailyOverviewPanel(ttk.Frame):

    def __init__(
        self,
        parent,
        localizer: AppLocalizer,
        daily_overview_service: DailyOverviewService
    ):
        super().__init__(parent)

        self.localizer = localizer
        self.daily_overview_service = daily_overview_service

        self.current_overview = None

        #
        # Layout
        #

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        #
        # Title
        #

        self.title_label = ttk.Label(
            self,
            text="DAILY OVERVIEW",
            font=("TkDefaultFont", 12, "bold")
        )

        self.title_label.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(15, 8)
        )

        #
        # Filters
        #

        self.filter_frame = ttk.Frame(self)

        self.filter_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 8)
        )

        self.show_sessions_var = tk.BooleanVar(value=True)
        self.show_short_absence_var = tk.BooleanVar(value=True)
        self.show_long_absence_var = tk.BooleanVar(value=True)
        self.show_tasks_var = tk.BooleanVar(value=True)

        self.sessions_checkbutton = ttk.Checkbutton(
            self.filter_frame,
            text="Sessions",
            variable=self.show_sessions_var,
            command=self._refresh_report
        )

        self.sessions_checkbutton.pack(
            side="left",
            padx=(0, 12)
        )

        self.short_absence_checkbutton = ttk.Checkbutton(
            self.filter_frame,
            text="Short inactivity",
            variable=self.show_short_absence_var,
            command=self._refresh_report
        )

        self.short_absence_checkbutton.pack(
            side="left",
            padx=(0, 12)
        )

        self.long_absence_checkbutton = ttk.Checkbutton(
            self.filter_frame,
            text="Long inactivity",
            variable=self.show_long_absence_var,
            command=self._refresh_report
        )

        self.long_absence_checkbutton.pack(
            side="left",
            padx=(0, 12)
        )

        self.tasks_checkbutton = ttk.Checkbutton(
            self.filter_frame,
            text="Tasks",
            variable=self.show_tasks_var,
            command=self._refresh_report
        )

        self.tasks_checkbutton.pack(
            side="left"
        )

        #
        # Report
        #

        report_frame = ttk.Frame(self)

        report_frame.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 10)
        )

        report_frame.columnconfigure(0, weight=1)
        report_frame.rowconfigure(0, weight=1)

        self.report_text = tk.Text(
            report_frame,
            wrap="none",
            borderwidth=0,
            highlightthickness=0,
            state="disabled",
            cursor="arrow"
        )

        self.report_text.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.report_scrollbar = ttk.Scrollbar(
            report_frame,
            orient="vertical",
            command=self.report_text.yview
        )

        self.report_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.report_text.configure(
            yscrollcommand=self.report_scrollbar.set
        )

        #
        # Text formatting
        #

        self.report_text.tag_configure(
            "section",
            font=("TkDefaultFont", 10, "bold"),
            spacing1=10,
            spacing3=5
        )

        self.report_text.tag_configure(
            "detail",
            lmargin1=20,
            lmargin2=20,
            spacing1=2,
            spacing3=2
        )

        self.report_text.tag_configure(
            "total",
            font=("TkDefaultFont", 10, "bold"),
            lmargin1=20,
            lmargin2=20,
            spacing1=4,
            spacing3=4
        )

        self.report_text.tag_configure(
            "summary",
            font=("TkDefaultFont", 10, "bold"),
            spacing1=10,
            spacing3=5
        )

        #
        # Keyboard / mouse behaviour
        #

        # self.report_text.bind(
        #     "<Button-1>",
        #     self._on_text_click
        # )

        self.clear()

    #
    # Public API
    #

    def clear(self):

        self.current_overview = None

        self._set_report_text("")

    def show(self, overview: DailyOverview):

        self.current_overview = overview

        self._refresh_report()

    def refresh_language(self):
        # The report currently uses hard-coded English labels.
        # Re-rendering is sufficient once localisation is added.
        if self.current_overview is not None:
            self._refresh_report()

    def show_daily_overview(self, day_period_id):

        daily_overview = (
            self.daily_overview_service.get_daily_overview(
                day_period_id
            )
        )

        self.show(daily_overview)

    #
    # Report rendering
    #

    def _refresh_report(self):

        if self.current_overview is None:
            self._set_report_text("")
            return

        overview = self.current_overview

        self.report_text.configure(state="normal")
        self.report_text.delete("1.0", "end")

        #
        # SESSION
        #

        if self.show_sessions_var.get():
            self._insert_section("SESSION")

            for session in overview.sessions:
                self._insert_detail(
                    self._format_period(session),
                    self._format_duration(session.duration_ms)
                )

        #
        # SHORT WORKSTATION INACTIVITY
        #

        if self.show_short_absence_var.get():
            self._insert_section(
                "SHORT WORKSTATION INACTIVITY"
            )

            for period in overview.short_absence_periods:
                self._insert_detail(
                    self._format_period(period),
                    self._format_duration(period.duration_ms)
                )

            self._insert_total(
                self._duration_ms(
                    overview.short_absence_periods
                )
            )

        #
        # LONG WORKSTATION INACTIVITY
        #

        if self.show_long_absence_var.get():
            self._insert_section(
                "LONG WORKSTATION INACTIVITY"
            )

            for period in overview.long_absence_periods:
                self._insert_detail(
                    self._format_period(period),
                    self._format_duration(period.duration_ms)
                )

            self._insert_total(
                self._duration_ms(
                    overview.long_absence_periods
                )
            )

        #
        # TASKS
        #

        if self.show_tasks_var.get():
            self._insert_section(
                "TASKS WORKED ON"
            )

            for task in overview.task_durations:
                self._insert_detail(
                    task.task_name,
                    self._format_duration(
                        task.duration_ms
                    )
                )

            self._insert_total(
                sum(
                    task.duration_ms or 0
                    for task in overview.task_durations
                ),
                label="Total tracked time"
            )

        #
        # If everything has been filtered out
        #

        if not self.report_text.get("1.0", "end-1c"):
            self.report_text.insert(
                "end",
                "No sections selected."
            )

        self.report_text.configure(state="disabled")

        self.report_text.yview_moveto(0)

    def _insert_section(self, text: str):

        # Add a blank line between sections, except before the first.
        if self.report_text.get("1.0", "end-1c"):
            self.report_text.insert("end", "\n")

        self.report_text.insert(
            "end",
            text + "\n",
            "section"
        )

    def _insert_detail(
        self,
        left_text: str,
        right_text: str
    ):

        self.report_text.insert(
            "end",
            f"{left_text:<42}{right_text:>12}\n",
            "detail"
        )

    def _insert_total(
        self,
        duration_ms: int,
        label: str = "Total"
    ):

        self.report_text.insert(
            "end",
            f"{label:<42}{self._format_duration(duration_ms):>12}\n",
            "total"
        )

    def _set_report_text(self, text: str):

        self.report_text.configure(state="normal")

        self.report_text.delete(
            "1.0",
            "end"
        )

        if text:
            self.report_text.insert(
                "end",
                text
            )

        self.report_text.configure(
            state="disabled"
        )

    #
    # Mouse / selection
    #

    # def _on_text_click(self, event):
    #
    #     # Keep the Text widget selectable/copyable while preventing editing.
    #     self.report_text.configure(state="normal")
    #
    #     self.report_text.event_generate(
    #         "<Button-1>"
    #     )
    #
    #     self.report_text.configure(state="disabled")
    #
    #     return "break"

    #
    # Formatting
    #

    @staticmethod
    def _duration_ms(periods) -> int:

        return sum(
            period.duration_ms or 0
            for period in periods
        )

    @staticmethod
    def _format_period(period) -> str:

        return (
            f"{DailyOverviewPanel._format_time(period.started_at_ms)}"
            f" – "
            f"{DailyOverviewPanel._format_time(period.ended_at_ms)}"
        )

    @staticmethod
    def _format_time(timestamp_ms: int) -> str:

        # Temporary implementation.
        # Replace with Kworcs ZonedTime formatting.
        dt = datetime.datetime.fromtimestamp(
            timestamp_ms / 1000
        )

        return dt.strftime("%H:%M")

    @staticmethod
    def _format_duration(duration_ms: int) -> str:

        if duration_ms is None:
            duration_ms = 0

        total_minutes = round(
            duration_ms / 60_000
        )

        hours, minutes = divmod(
            total_minutes,
            60
        )

        if hours:
            return f"{hours}h {minutes:02d}m"

        return f"{minutes}m"


# import tkinter as tk
# from tkinter import ttk
#
# from kworcs.application.i18n.Localizer import AppLocalizer
# from kworcs.ui.Tabs.Reports.DailyOverview import DailyOverview
# from kworcs.ui.Tabs.Reports.DailyOverviewService import DailyOverviewService
#
#
# class DailyOverviewPanel(ttk.Frame):
#
#     def __init__(
#         self,
#         parent,
#         localizer: AppLocalizer,
#         daily_overview_service: DailyOverviewService
#     ):
#         super().__init__(parent)
#
#         self.localizer = localizer
#         self.daily_overview_service = daily_overview_service
#
#         self.columnconfigure(0, weight=1)
#         self.rowconfigure(1, weight=1)
#
#         #
#         # Title
#         #
#
#         self.title_label = ttk.Label(
#             self,
#             text="DAILY OVERVIEW",
#             font=("TkDefaultFont", 12, "bold")
#         )
#
#         self.title_label.grid(
#             row=0,
#             column=0,
#             sticky="ew",
#             padx=20,
#             pady=(15, 10)
#         )
#
#         #
#         # Scrollable report
#         #
#
#         report_container = ttk.Frame(self)
#
#         report_container.grid(
#             row=1,
#             column=0,
#             sticky="nsew",
#             padx=20,
#             pady=(0, 10)
#         )
#
#         report_container.columnconfigure(0, weight=1)
#         report_container.rowconfigure(0, weight=1)
#
#         self.report_canvas = tk.Canvas(
#             report_container,
#             highlightthickness=0,
#             borderwidth=0
#         )
#
#         self.report_canvas.grid(
#             row=0,
#             column=0,
#             sticky="nsew"
#         )
#
#         self.report_scrollbar = ttk.Scrollbar(
#             report_container,
#             orient="vertical",
#             command=self.report_canvas.yview
#         )
#
#         self.report_scrollbar.grid(
#             row=0,
#             column=1,
#             sticky="ns"
#         )
#
#         self.report_canvas.configure(
#             yscrollcommand=self.report_scrollbar.set
#         )
#
#         self.report_frame = ttk.Frame(
#             self.report_canvas
#         )
#
#         self.report_window = self.report_canvas.create_window(
#             (0, 0),
#             window=self.report_frame,
#             anchor="nw"
#         )
#
#         self.report_frame.bind(
#             "<Configure>",
#             self._report_frame_configure
#         )
#
#         self.report_canvas.bind(
#             "<Configure>",
#             self._report_canvas_configure
#         )
#
#         self.report_canvas.bind(
#             "<Enter>",
#             self._bind_mousewheel
#         )
#
#         self.report_canvas.bind(
#             "<Leave>",
#             self._unbind_mousewheel
#         )
#
#         self.clear()
#
#     def _report_frame_configure(self, event=None):
#         self.report_canvas.configure(
#             scrollregion=self.report_canvas.bbox("all")
#         )
#
#     def _report_canvas_configure(self, event):
#         self.report_canvas.itemconfigure(
#             self.report_window,
#             width=event.width
#         )
#
#     def _bind_mousewheel(self, event=None):
#         self.report_canvas.bind_all(
#             "<MouseWheel>",
#             self._on_mousewheel
#         )
#
#     def _unbind_mousewheel(self, event=None):
#         self.report_canvas.unbind_all(
#             "<MouseWheel>"
#         )
#
#     def _on_mousewheel(self, event):
#         self.report_canvas.yview_scroll(
#             int(-1 * (event.delta / 120)),
#             "units"
#         )
#
#     def clear(self):
#
#         for child in self.report_frame.winfo_children():
#             child.destroy()
#
#         self.report_canvas.yview_moveto(0)
#
#     def show(self, overview: DailyOverview):
#
#         self.clear()
#
#         row = 0
#
#         #
#         # SESSION
#         #
#
#         row = self._add_section_title(
#             row,
#             "SESSION"
#         )
#
#         for session in overview.sessions:
#             self._add_period_row(
#                 row,
#                 session
#             )
#             row += 1
#
#         #
#         # SHORT WORKSTATION INACTIVITY
#         #
#
#         row += 1
#
#         row = self._add_section_title(
#             row,
#             "SHORT WORKSTATION INACTIVITY"
#         )
#
#         for period in overview.short_absence_periods:
#             self._add_period_row(
#                 row,
#                 period
#             )
#             row += 1
#
#         self._add_total_row(
#             row,
#             self._duration_ms(
#                 overview.short_absence_periods
#             )
#         )
#         row += 1
#
#         #
#         # LONG WORKSTATION INACTIVITY
#         #
#
#         row += 1
#
#         row = self._add_section_title(
#             row,
#             "LONG WORKSTATION INACTIVITY"
#         )
#
#         for period in overview.long_absence_periods:
#             self._add_period_row(
#                 row,
#                 period
#             )
#             row += 1
#
#         self._add_total_row(
#             row,
#             self._duration_ms(
#                 overview.long_absence_periods
#             )
#         )
#         row += 1
#
#         #
#         # TASKS
#         #
#
#         row += 1
#
#         row = self._add_section_title(
#             row,
#             "TASKS WORKED ON"
#         )
#
#         for task in overview.task_durations:
#             self._add_task_row(
#                 row,
#                 task.task_name,
#                 task.duration_ms
#             )
#             row += 1
#
#         self._add_total_row(
#             row,
#             sum(
#                 task.duration_ms
#                 for task in overview.task_durations
#             ),
#             label="Total tracked time"
#         )
#
#         self.report_canvas.update_idletasks()
#         self.report_canvas.yview_moveto(0)
#
#     def _add_section_title(
#         self,
#         row: int,
#         text: str
#     ) -> int:
#
#         label = ttk.Label(
#             self.report_frame,
#             text=text,
#             font=("TkDefaultFont", 10, "bold")
#         )
#
#         label.grid(
#             row=row,
#             column=0,
#             columnspan=2,
#             sticky="w",
#             pady=(10, 6)
#         )
#
#         return row + 1
#
#     def _add_period_row(
#         self,
#         row: int,
#         period
#     ):
#
#         self._add_row(
#             row,
#             self._format_period(period),
#             self._format_duration(period.duration_ms)
#         )
#
#     def _add_task_row(
#         self,
#         row: int,
#         name: str,
#         duration_ms: int
#     ):
#
#         self._add_row(
#             row,
#             name,
#             self._format_duration(duration_ms)
#         )
#
#     def _add_total_row(
#         self,
#         row: int,
#         duration_ms: int,
#         label: str = "Total"
#     ):
#
#         font = (
#             "TkDefaultFont",
#             10,
#             "bold"
#         )
#
#         left = ttk.Label(
#             self.report_frame,
#             text=label,
#             font=font
#         )
#
#         left.grid(
#             row=row,
#             column=0,
#             sticky="w",
#             pady=(4, 0)
#         )
#
#         right = ttk.Label(
#             self.report_frame,
#             text=self._format_duration(duration_ms),
#             font=font
#         )
#
#         right.grid(
#             row=row,
#             column=1,
#             sticky="e",
#             pady=(4, 0)
#         )
#
#     def _add_row(
#         self,
#         row: int,
#         left_text: str,
#         right_text: str
#     ):
#
#         left = ttk.Label(
#             self.report_frame,
#             text=left_text
#         )
#
#         left.grid(
#             row=row,
#             column=0,
#             sticky="w",
#             pady=2
#         )
#
#         right = ttk.Label(
#             self.report_frame,
#             text=right_text
#         )
#
#         right.grid(
#             row=row,
#             column=1,
#             sticky="e",
#             pady=2
#         )
#
#         self.report_frame.columnconfigure(
#             0,
#             weight=1
#         )
#
#     @staticmethod
#     def _duration_ms(periods) -> int:
#         return sum(
#             period.duration_ms
#             for period in periods
#         )
#
#     @staticmethod
#     def _format_period(period) -> str:
#         return (
#             f"{DailyOverviewPanel._format_time(period.started_at_ms)}"
#             f" – "
#             f"{DailyOverviewPanel._format_time(period.ended_at_ms)}"
#         )
#
#     @staticmethod
#     def _format_time(timestamp_ms: int) -> str:
#         # Temporary implementation.
#         # Replace with Kworcs ZonedTime formatting.
#         import datetime
#
#         dt = datetime.datetime.fromtimestamp(
#             timestamp_ms / 1000
#         )
#
#         return dt.strftime("%H:%M")
#
#     @staticmethod
#     def _format_duration(duration_ms: int) -> str:
#
#         total_minutes = round(duration_ms / 60_000)
#
#         hours, minutes = divmod(
#             total_minutes,
#             60
#         )
#
#         if hours:
#             return f"{hours}h {minutes:02d}m"
#
#         return f"{minutes}m"
#
#     def refresh_language(self):
#         pass
#         # self.show_daily_overview()
#
#     def show_daily_overview(self, day_period_id):
#
#         daily_overview = (
#             self.daily_overview_service.get_daily_overview(
#                 day_period_id
#             )
#         )
#
#         self.show(daily_overview)
#
#
# # import tkinter as tk
# # from tkinter import ttk
# #
# # from kworcs.application.i18n.Localizer import AppLocalizer
# # from kworcs.ui.Tabs.Reports.DailyOverview import DailyOverview
# # from kworcs.ui.Tabs.Reports.DailyOverviewService import DailyOverviewService
# #
# #
# # class DailyOverviewPanel(ttk.Frame):
# #
# #     def __init__(
# #         self,
# #         parent,
# #         localizer: AppLocalizer,
# #         daily_overview_service: DailyOverviewService
# #     ):
# #         super().__init__(parent)
# #
# #         self.localizer = localizer
# #         self.daily_overview_service = daily_overview_service
# #
# #         self.columnconfigure(0, weight=1)
# #
# #         #
# #         # Title
# #         #
# #
# #         self.title_label = ttk.Label(
# #             self,
# #             text="DAILY OVERVIEW",
# #             font=("TkDefaultFont", 12, "bold")
# #         )
# #
# #         self.title_label.pack(
# #             anchor="w",
# #             padx=20,
# #             pady=(15, 10)
# #         )
# #
# #         #
# #         # Report
# #         #
# #
# #         self.report_frame = ttk.Frame(self)
# #
# #         self.report_frame.pack(
# #             fill="both",
# #             expand=True,
# #             padx=20,
# #             pady=(0, 10)
# #         )
# #
# #         self.clear()
# #
# #     def clear(self):
# #
# #         for child in self.report_frame.winfo_children():
# #             child.destroy()
# #
# #     def show(self, overview: DailyOverview):
# #
# #         for child in self.report_frame.winfo_children():
# #             child.destroy()
# #
# #         row = 0
# #
# #         #
# #         # SESSION
# #         #
# #
# #         row = self._add_section_title(
# #             row,
# #             "SESSION"
# #         )
# #
# #         for session in overview.sessions:
# #             self._add_period_row(
# #                 row,
# #                 session
# #             )
# #             row += 1
# #
# #         #
# #         # SHORT WORKSTATION INACTIVITY
# #         #
# #
# #         row += 1
# #
# #         row = self._add_section_title(
# #             row,
# #             "SHORT WORKSTATION INACTIVITY"
# #         )
# #
# #         for period in overview.short_absence_periods:
# #             self._add_period_row(
# #                 row,
# #                 period
# #             )
# #             row += 1
# #
# #         self._add_total_row(
# #             row,
# #             self._duration_ms(
# #                 overview.short_absence_periods
# #             )
# #         )
# #         row += 1
# #
# #         #
# #         # LONG WORKSTATION INACTIVITY
# #         #
# #
# #         row += 1
# #
# #         row = self._add_section_title(
# #             row,
# #             "LONG WORKSTATION INACTIVITY"
# #         )
# #
# #         for period in overview.long_absence_periods:
# #             self._add_period_row(
# #                 row,
# #                 period
# #             )
# #             row += 1
# #
# #         self._add_total_row(
# #             row,
# #             self._duration_ms(
# #                 overview.long_absence_periods
# #             )
# #         )
# #         row += 1
# #
# #         #
# #         # TASKS
# #         #
# #
# #         row += 1
# #
# #         row = self._add_section_title(
# #             row,
# #             "TASKS WORKED ON"
# #         )
# #
# #         for task in overview.task_durations:
# #             self._add_task_row(
# #                 row,
# #                 task.task_name,
# #                 task.duration_ms
# #             )
# #             row += 1
# #
# #         self._add_total_row(
# #             row,
# #             sum(
# #                 task.duration_ms
# #                 for task in overview.task_durations
# #             ),
# #             label="Total tracked time"
# #         )
# #
# #     def _add_section_title(
# #         self,
# #         row: int,
# #         text: str
# #     ) -> int:
# #
# #         label = ttk.Label(
# #             self.report_frame,
# #             text=text,
# #             font=("TkDefaultFont", 10, "bold")
# #         )
# #
# #         label.grid(
# #             row=row,
# #             column=0,
# #             columnspan=2,
# #             sticky="w",
# #             pady=(10, 6)
# #         )
# #
# #         return row + 1
# #
# #     def _add_period_row(
# #         self,
# #         row: int,
# #         period
# #     ):
# #
# #         self._add_row(
# #             row,
# #             self._format_period(period),
# #             self._format_duration(period.duration_ms)
# #         )
# #
# #     def _add_task_row(
# #         self,
# #         row: int,
# #         name: str,
# #         duration_ms: int
# #     ):
# #
# #         self._add_row(
# #             row,
# #             name,
# #             self._format_duration(duration_ms)
# #         )
# #
# #     def _add_total_row(
# #         self,
# #         row: int,
# #         duration_ms: int,
# #         label: str = "Total"
# #     ):
# #
# #         font = (
# #             "TkDefaultFont",
# #             10,
# #             "bold"
# #         )
# #
# #         left = ttk.Label(
# #             self.report_frame,
# #             text=label,
# #             font=font
# #         )
# #
# #         left.grid(
# #             row=row,
# #             column=0,
# #             sticky="w",
# #             pady=(4, 0)
# #         )
# #
# #         right = ttk.Label(
# #             self.report_frame,
# #             text=self._format_duration(duration_ms),
# #             font=font
# #         )
# #
# #         right.grid(
# #             row=row,
# #             column=1,
# #             sticky="e",
# #             pady=(4, 0)
# #         )
# #
# #     def _add_row(
# #         self,
# #         row: int,
# #         left_text: str,
# #         right_text: str
# #     ):
# #
# #         left = ttk.Label(
# #             self.report_frame,
# #             text=left_text
# #         )
# #
# #         left.grid(
# #             row=row,
# #             column=0,
# #             sticky="w",
# #             pady=2
# #         )
# #
# #         right = ttk.Label(
# #             self.report_frame,
# #             text=right_text
# #         )
# #
# #         right.grid(
# #             row=row,
# #             column=1,
# #             sticky="e",
# #             pady=2
# #         )
# #
# #         self.report_frame.columnconfigure(
# #             0,
# #             weight=1
# #         )
# #
# #     @staticmethod
# #     def _duration_ms(periods) -> int:
# #         return sum(
# #             period.duration_ms
# #             for period in periods
# #         )
# #
# #     @staticmethod
# #     def _format_period(period) -> str:
# #         return (
# #             f"{DailyOverviewPanel._format_time(period.started_at_ms)}"
# #             f" – "
# #             f"{DailyOverviewPanel._format_time(period.ended_at_ms)}"
# #         )
# #
# #     @staticmethod
# #     def _format_time(timestamp_ms: int) -> str:
# #         # Temporary implementation.
# #         # Replace with Kworcs ZonedTime formatting.
# #         import datetime
# #
# #         dt = datetime.datetime.fromtimestamp(
# #             timestamp_ms / 1000
# #         )
# #
# #         return dt.strftime("%H:%M")
# #
# #     @staticmethod
# #     def _format_duration(duration_ms: int) -> str:
# #
# #         total_minutes = round(duration_ms / 60_000)
# #
# #         hours, minutes = divmod(
# #             total_minutes,
# #             60
# #         )
# #
# #         if hours:
# #             return f"{hours}h {minutes:02d}m"
# #
# #         return f"{minutes}m"
# #
# #     def refresh_language(self):
# #         pass
# #         #self.show_daily_overview()
# #
# #     def show_daily_overview(self, day_period_id):
# #         daily_overview = self.daily_overview_service.get_daily_overview(
# #             day_period_id
# #         )
# #         self.clear()
# #         self.show(daily_overview)
# #
