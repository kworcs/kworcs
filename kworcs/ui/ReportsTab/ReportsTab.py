from tkinter import ttk

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.stateful_services.PeriodManager import PeriodManager
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from kworcs.ui.ReportsTab.DailyOverviewService import DailyOverviewService
from kworcs.ui.ReportsTab.TimesheetTab import TimesheetTab


class ReportsTab(ttk.Frame):
    def __init__(
            self,
            parent : ttk.Notebook,
            localizer : AppLocalizer,
            metrics_repo: MetricsRepo,
            date_manager: PeriodManager,
            daily_overview_service : DailyOverviewService
    ):
        super().__init__(parent)
        self.localizer = localizer
        self.metrics_repo = metrics_repo
        self.date_manager = date_manager
        self.daily_overview_service = daily_overview_service
        self.parent = parent
        self._build_ui()

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, sticky="nsew",
                           padx=10,  # horizontal offset
                           pady=10  # vertical offset
                           )

        self.timesheet_tab = TimesheetTab(
            self.notebook,
            self.localizer,
            self.metrics_repo,
            self.date_manager,
            self.daily_overview_service
        )
        self.notebook.add(self.timesheet_tab, text=self.localizer.t("tabs.reports.timesheet_tab.title"))

    def refresh_language(self):
        self.notebook.tab(self.timesheet_tab, text=self.localizer.t("tabs.reports.timesheet_tab.title"))
        self.timesheet_tab.refresh_language()

