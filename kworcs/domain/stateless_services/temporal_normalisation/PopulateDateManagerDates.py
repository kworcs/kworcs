from dataclasses import dataclass

from kworcs.application.Events.publishers.DatePeriodsUpdatedPublisher import DatePeriodsUpdatedPublisher
from kworcs.infrastructure.database.dto.periods import AvailablePeriods, PeriodOption
from kworcs.domain.stateful_services.PeriodManager import PeriodManager
from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo


@dataclass(frozen=True)
class PopulateDateManagerDates:
    metrics_repo: MetricsRepo
    date_manager : PeriodManager
    repo_mediator : RepoMediator
    date_periods_updated_publisher : DatePeriodsUpdatedPublisher

    def execute(self) -> AvailablePeriods:
        available_periods = AvailablePeriods(
            days=self._get_period_options("day"),
            weeks=self._get_period_options("week"),
            months=self._get_period_options("month"),
            quarters=self._get_period_options("quarter"),
            years=self._get_period_options("year"),
        )
        self.date_manager.set_available_periods(available_periods)
        self.date_periods_updated_publisher.publish(available_periods)

    def _get_period_options(self, period_type: str) -> list[PeriodOption]:
        rows = self.repo_mediator.db_connection.connection.execute(
            """
            SELECT DISTINCT
                p.id,
                p.year,
                p.month,
                p.day,
                p.week,
                p.quarter
            FROM task_duration_metrics m
            JOIN periods p
                ON p.id = m.period_id
            WHERE p.period_type = ?
            ORDER BY
                p.year,
                p.month,
                p.week,
                p.day
            """,
            (period_type,),
        ).fetchall()

        return [
            PeriodOption(
                period_id=row["id"],
                label=self._build_label(period_type, row),
            )
            for row in rows
        ]

    @staticmethod
    def _build_label(period_type, row):
        if period_type == "day":     return f"{row['year']:04d}-{row['month']:02d}-{row['day']:02d}"
        if period_type == "week":    return f"{row['year']:04d}-W{row['week']:02d}"
        if period_type == "month":   return f"{row['year']:04d}-{row['month']:02d}"
        if period_type == "quarter": return f"{row['year']:04d}-Q{row['quarter']}"
        if period_type == "year":    return str(row["year"])

        raise ValueError(f"Unsupported period type={period_type}")
