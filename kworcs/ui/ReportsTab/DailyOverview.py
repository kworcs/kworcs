from dataclasses import dataclass

from kworcs.ui.ReportsTab.DailyOverviewSessionMode import DailyOverviewSessionMode
from kworcs.ui.ReportsTab.TaskDurationDto import TaskDurationDto
from kworcs.ui.ReportsTab.TimePeriod import TimePeriod


@dataclass
class DailyOverview:
    session_mode: DailyOverviewSessionMode

    sessions: list[TimePeriod]
    activity_span: TimePeriod | None

    short_absence_periods: list[TimePeriod]
    long_absence_periods: list[TimePeriod]

    task_durations: list[TaskDurationDto]