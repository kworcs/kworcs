from kworcs.infrastructure.database.DbConnection import DbConnection
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo
from kworcs.infrastructure.database.repositories.DailyTaskStatsRepo import DailyTaskStatsRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeboxRepo import DayBoundedTimeboxRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeEntryRepo import DayBoundedTimeEntryRepo
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from dataclasses import dataclass


@dataclass(frozen=True)
class RepoMediator:
    db_connection: DbConnection
    task_repo : TaskRepo
    time_repo : TimeEntryRepo
    timebox_repo : TimeboxRepo
    app_state_repo : AppStateRepo
    daily_task_stats_repo : DailyTaskStatsRepo
    days_repo : PeriodRepo
    day_bounded_time_entry_repo : DayBoundedTimeEntryRepo
    day_bounded_timebox_repo : DayBoundedTimeboxRepo
    metrics_repo : MetricsRepo

    def commit(self): self.db_connection.connection.commit()
    def rollback(self): self.db_connection.connection.rollback()
