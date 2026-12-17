from dataclasses import dataclass
import logging

from kworcs.infrastructure.database.repositories.AbsenceRepo import AbsenceRepo
from kworcs.infrastructure.database.repositories.DayBoundedAbsenceRepo import DayBoundedAbsenceRepo
from kworcs.infrastructure.database.repositories.DayBoundedSessionRepo import DayBoundedSessionRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeEntryRepo import DayBoundedTimeEntryRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeboxRepo import DayBoundedTimeboxRepo
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from kworcs.infrastructure.database.repositories.SessionRepo import SessionRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.infrastructure.database.repositories.TemporalRepo import TemporalDto
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo
from kworcs.ui.ReportsTab.DailyOverview import DailyOverview
from kworcs.ui.ReportsTab.DailyOverviewSessionMode import DailyOverviewSessionMode
from kworcs.ui.ReportsTab.TimePeriod import TimePeriod

logger = logging.getLogger(__name__)


@dataclass
class DailyOverviewService:
    session_repo: SessionRepo
    absence_repo: AbsenceRepo
    db_session_repo: DayBoundedSessionRepo
    db_absence_repo: DayBoundedAbsenceRepo
    timebox_repo: TimeboxRepo
    time_entry_repo: TimeEntryRepo
    db_timebox_repo: DayBoundedTimeboxRepo
    db_time_entry_repo: DayBoundedTimeEntryRepo
    task_repo : TaskRepo
    metrics_repo : MetricsRepo

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    # def execute(self, new_timezone_id : int) -> None:
    #     for repo in [
    #         self.session_repo,
    #         self.absence_repo,
    #         self.db_session_repo,
    #         self.db_absence_repo,
    #         self.timebox_repo,
    #         self.time_entry_repo,
    #         self.db_timebox_repo,
    #         self.db_time_entry_repo,
    #     ]:
    #         pass

# ┌─────────────────────────────────────────────────────────────────────┐
# │ PeriodSelectorWidget                                                │
# ├───────────────────────┬─────────────────────────────────────────────┤
# │                       │                                             │
# │  DAY       HOURS      │  DAILY OVERVIEW                             │
# │                       │                                             │
# │  Sep 14    4.9        │  SESSION                                    │
# │  Sep 13    6.2        │  08:42 – 17:31                    8h 49m    │
# │  Sep 12    3.1        │                                             │
# │                       │  SHORT WORKSTATION INACTIVITY               │
# │  TOTAL     14.2       │  10:14 – 10:21                    7m        │
# │                       │  14:22 – 14:31                    9m        │
# │                       │  Total                            16m       │
# │                       │                                             │
# │                       │  LONG WORKSTATION INACTIVITY                │
# │                       │  12:15 – 13:02                    47m       │
# │                       │  Total                            47m       │
# │                       │                                             │
# │                       │  TASKS WORKED ON                            │
# │                       │  SessionMgr                       2h 14m    │
# │                       │  Workstation repo                 1h 32m    │
# │                       │  Daily overview                   1h 07m    │
# │                       │                                             │
# │                       │  Total tracked time               4h 53m    │
# └───────────────────────┴─────────────────────────────────────────────┘

    def get_daily_overview(self, day_period_id) -> DailyOverview:
        db_session_dtos = self.db_session_repo.get_dto_vector_where("day_id", day_period_id)
        l = len(db_session_dtos)
        if l == 0:
            session_mode = DailyOverviewSessionMode.NONE
        else:
            session_mode = DailyOverviewSessionMode.SESSION

        short_absence_periods, long_absence_periods = self.get_short_and_long_time_periods(
            dtos=self.db_absence_repo.get_dto_vector_where("day_id", day_period_id),
            length_ms=30 * 60 * 60 * 1000
        )

        daily_overview = DailyOverview(
            session_mode,
            sessions=self.get_time_periods(db_session_dtos),
            activity_span=TimePeriod(
                started_at_ms=db_session_dtos[0].started_at_ms,
                ended_at_ms=db_session_dtos[l - 1].ended_at_ms,
            ) if l > 0 else None,
            short_absence_periods=short_absence_periods,
            long_absence_periods=long_absence_periods,
            task_durations=self.metrics_repo.get_task_durations_where_day_id(day_period_id),
        )
        return daily_overview

    def get_time_periods(self, dtos : TemporalDto) -> list[TimePeriod]:
        result = [
            dto.to_time_period()
            for dto in dtos
        ]
        return result

    def get_short_and_long_time_periods(
            self,
            dtos: TemporalDto,
            length_ms: int
    ) -> tuple[list[TimePeriod], list[TimePeriod]]:
        time_periods = self.get_time_periods(dtos)
        short_time_periods = [
            time_period
            for time_period in time_periods
            if time_period.duration_ms < length_ms
        ]
        long_time_periods = [
            time_period
            for time_period in time_periods
            if time_period.duration_ms >= length_ms
        ]
        return (short_time_periods, long_time_periods)