from dataclasses import dataclass
import logging
from typing import Iterable

from kworcs.domain.stateless_services.temporal_normalisation.PopulatePeriodRecords import PopulatePeriodRecords
from kworcs.domain.stateless_services.temporal_normalisation.SessionTemporalNormalisation import SessionTemporalNormalisation
from kworcs.domain.stateless_services.temporal_normalisation.TimeboxTemporalNormalisation import TimeboxTemporalNormalisation
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# DTOs
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TaskPeriodDuration:
    """
    Duration calculated from temporal-normalised timebox data for one
    task/period combination.
    """

    task_id: int
    period_id: int
    duration_ms: int
    absence_ms: int


@dataclass(frozen=True)
class ExistingTaskDurationMetric:
    """
    Existing persisted metric.

    duration_ms / absence_ms are the sealed values.
    current_duration_ms / current_absence_ms are the values which are
    allowed to change while the period is current.
    """

    task_id: int
    period_type: str
    period_id: int
    current_duration_ms: int | None
    current_absence_ms: int | None
    duration_ms: int | None
    absence_ms: int | None


@dataclass(frozen=True)
class TaskDurationMetric:
    """
    Result of the metric calculation.

    This DTO contains the complete desired state of one metrics row.
    """

    task_id: int
    period_type: str
    period_id: int
    current_duration_ms: int | None
    current_absence_ms: int | None
    duration_ms: int | None
    absence_ms: int | None


# ---------------------------------------------------------------------------
# Pure calculation
# ---------------------------------------------------------------------------

def calculate_task_duration_metric(
    period: str,
    current_period_id: int,
    calculated: TaskPeriodDuration,
    existing: ExistingTaskDurationMetric | None,
) -> TaskDurationMetric:
    """
    Calculate the desired metric state for one task/period.

    Current period:
        current_* values are refreshed on every calculation.
        sealed duration/absence remain NULL.

    Historical period:
        current_* values are retained for diagnostic/current-state purposes.
        duration/absence are sealed exactly once.

    This function contains no database access and no logging side effects.
    It is therefore directly unit-testable.
    """

    is_current = (calculated.period_id == current_period_id)

    # logger.debug(
    #     "Calculating task duration metric: "
    #     "task_id=%s period=%s period_id=%s current=%s "
    #     "duration_ms=%s absence_ms=%s "
    #     "existing=%s",
    #     calculated.task_id,
    #     period,
    #     calculated.period_id,
    #     is_current,
    #     calculated.duration_ms,
    #     calculated.absence_ms,
    #     existing,
    # )

    if is_current:
        metric = TaskDurationMetric(
            task_id=calculated.task_id,
            period_type=period,
            period_id=calculated.period_id,
            current_duration_ms=calculated.duration_ms,
            current_absence_ms=calculated.absence_ms,
            duration_ms=None,
            absence_ms=None,
        )

    # if is_current:
    #     metric = TaskDurationMetric(
    #         task_id=calculated.task_id,
    #         period_type=period,
    #         period_id=calculated.period_id,
    #         current_duration_ms=calculated.duration_ms,
    #         current_absence_ms=calculated.absence_ms,
    #         duration_ms=(
    #             existing.duration_ms
    #             if existing is not None
    #             else None
    #         ),
    #         absence_ms=(
    #             existing.absence_ms
    #             if existing is not None
    #             else None
    #         ),
    #     )

        # logger.debug(
        #     "Task duration metric refreshed as current: "
        #     "task_id=%s period=%s period_id=%s",
        #     calculated.task_id,
        #     period,
        #     calculated.period_id,
        # )

        return metric

    # Historical period: seal once.
    #
    # This is the Python equivalent of:
    #
    #   COALESCE(existing.duration_ms, calculated.duration_ms)
    #
    # The first calculation after the period has closed establishes the
    # immutable historical value. Subsequent calculations cannot overwrite it.

    metric = TaskDurationMetric(
        task_id=calculated.task_id,
        period_type=period,
        period_id=calculated.period_id,
        current_duration_ms=None,
        current_absence_ms=None,
        duration_ms=(
            existing.duration_ms
            if existing and existing.duration_ms is not None
            else calculated.duration_ms
        ),
        absence_ms=(
            existing.absence_ms
            if existing and existing.absence_ms is not None
            else calculated.absence_ms
        ),
    )

    # metric = TaskDurationMetric(
    #     task_id=calculated.task_id,
    #     period_type=period,
    #     period_id=calculated.period_id,
    #     current_duration_ms=(
    #         existing.current_duration_ms
    #         if existing is not None
    #         else None
    #     ),
    #     current_absence_ms=(
    #         existing.current_absence_ms
    #         if existing is not None
    #         else None
    #     ),
    #     duration_ms=(
    #         existing.duration_ms
    #         if existing is not None and existing.duration_ms is not None
    #         else calculated.duration_ms
    #     ),
    #     absence_ms=(
    #         existing.absence_ms
    #         if existing is not None and existing.absence_ms is not None
    #         else calculated.absence_ms
    #     ),
    # )

    # logger.debug(
    #     "Task duration metric sealed: "
    #     "task_id=%s period=%s period_id=%s "
    #     "duration_ms=%s absence_ms=%s",
    #     calculated.task_id,
    #     period,
    #     calculated.period_id,
    #     metric.duration_ms,
    #     metric.absence_ms,
    # )

    return metric


# def calculate_task_duration_metrics(
#     period: str,
#     current_period_id: int,
#     calculated: Iterable[TaskPeriodDuration],
#     existing: Iterable[ExistingTaskDurationMetric],
# ) -> list[TaskDurationMetric]:

def calculate_task_duration_metrics(
            period: str,
            current_period_id: int,
            calculated: list[TaskPeriodDuration],
            existing: list[ExistingTaskDurationMetric],
    ) -> list[TaskDurationMetric]:
    """
    Calculate all task duration metrics for one period type.

    Pure domain operation apart from logging.
    """

    existing_by_key = {
        (item.task_id, item.period_id): item
        for item in existing
    }

    results: list[TaskDurationMetric] = []

    for item in calculated:
        existing_metric = existing_by_key.get(
            (item.task_id, item.period_id)
        )

        results.append(
            calculate_task_duration_metric(
                period=period,
                current_period_id=current_period_id,
                calculated=item,
                existing=existing_metric,
            )
        )

    # logger.debug(
    #     "Calculated task duration metrics: "
    #     "period=%s current_period_id=%s calculated=%d results=%d",
    #     period,
    #     current_period_id,
    #     len(calculated),
    #     len(results),
    # )

    # logger.debug(
    #     "Calculated task duration metrics: "
    #     "period=%s current_period_id=%s calculated=%d results=%d",
    #     period,
    #     current_period_id,
    #     len(list(calculated)) if not isinstance(calculated, list) else len(calculated),
    #     len(results),
    # )

    return results


# ---------------------------------------------------------------------------
# Database access
# ---------------------------------------------------------------------------

def _get_task_period_durations(
    period: str,
    repo_mediator: RepoMediator,
) -> list[TaskPeriodDuration]:
    """
    Retrieve aggregated duration data from the temporal model.

    SQL is deliberately limited to data retrieval/aggregation.
    No business rules are implemented here.
    """

    period_column = f"{period}_id"

    sql = f"""
        SELECT
            task_id,
            {period_column} AS period_id,
            SUM(duration_ms) AS duration_ms,
            SUM(absence_ms) AS absence_ms
        FROM day_bounded_timeboxes
        WHERE {period_column} IS NOT NULL
        GROUP BY
            task_id,
            {period_column}
        ORDER BY
            task_id,
            {period_column}
    """

    rows = repo_mediator.db_connection.connection.execute(sql).fetchall()

    result = [
        TaskPeriodDuration(
            task_id=row["task_id"],
            period_id=row["period_id"],
            duration_ms=row["duration_ms"] or 0,
            absence_ms=row["absence_ms"] or 0,
        )
        for row in rows
    ]

    # logger.debug(
    #     "Loaded task period durations: period=%s rows=%d",
    #     period,
    #     len(result),
    # )

    return result


def _get_existing_metrics(
    period: str,
    repo_mediator: RepoMediator,
) -> list[ExistingTaskDurationMetric]:
    """
    Load existing metrics for the selected period type.
    """

    sql = """
        SELECT
            task_id,
            period_type,
            period_id,
            current_duration_ms,
            current_absence_ms,
            duration_ms,
            absence_ms
        FROM task_duration_metrics
        WHERE period_type = ?
    """

    rows = repo_mediator.db_connection.connection.execute(
        sql,
        (period,),
    ).fetchall()

    result = [
        ExistingTaskDurationMetric(
            task_id=row["task_id"],
            period_type=row["period_type"],
            period_id=row["period_id"],
            current_duration_ms=row["current_duration_ms"],
            current_absence_ms=row["current_absence_ms"],
            duration_ms=row["duration_ms"],
            absence_ms=row["absence_ms"],
        )
        for row in rows
    ]

    # logger.debug(
    #     "Loaded existing task duration metrics: period=%s rows=%d",
    #     period,
    #     len(result),
    # )

    return result


def _save_metrics(
    metrics: Iterable[TaskDurationMetric],
    repo_mediator: RepoMediator,
) -> None:
    """
    Persist calculated metrics.

    Persistence is intentionally dumb: the domain calculation has already
    decided what every column should contain.
    """

    sql = """
        INSERT INTO task_duration_metrics (
            task_id,
            period_type,
            period_id,
            current_duration_ms,
            current_absence_ms,
            duration_ms,
            absence_ms
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(task_id, period_type, period_id)
        DO UPDATE SET
            current_duration_ms = excluded.current_duration_ms,
            current_absence_ms = excluded.current_absence_ms,
            duration_ms = excluded.duration_ms,
            absence_ms = excluded.absence_ms
    """

    rows = [
        (
            metric.task_id,
            metric.period_type,
            metric.period_id,
            metric.current_duration_ms,
            metric.current_absence_ms,
            metric.duration_ms,
            metric.absence_ms,
        )
        for metric in metrics
    ]

    if not rows:
        return

    repo_mediator.db_connection.connection.executemany(
        sql,
        rows,
    )

    # logger.debug(
    #     "Persisted task duration metrics: rows=%d",
    #     len(rows),
    # )


# ---------------------------------------------------------------------------
# Period calculation
# ---------------------------------------------------------------------------

def calculate_period_metrics(
    period: str,
    app_state_repo: AppStateRepo,
    repo_mediator: RepoMediator,
) -> None:
    """
    Calculate and persist task duration metrics for one period type.

    The database is responsible only for:
        1. aggregating temporal data;
        2. retrieving existing metric state;
        3. persisting the calculated result.

    The current/sealed business rule lives in the pure calculation functions
    above.
    """

    current_period_id = app_state_repo.get_current_period_id(period)

    # logger.info(
    #     "Calculating task duration metrics: "
    #     "period=%s current_period_id=%s",
    #     period,
    #     current_period_id,
    # )

    calculated = _get_task_period_durations(
        period=period,
        repo_mediator=repo_mediator,
    )

    existing = _get_existing_metrics(
        period=period,
        repo_mediator=repo_mediator,
    )

    metrics = calculate_task_duration_metrics(
        period=period,
        current_period_id=current_period_id,
        calculated=calculated,
        existing=existing,
    )

    _save_metrics(
        metrics=metrics,
        repo_mediator=repo_mediator,
    )

    # logger.info(
    #     "Task duration metrics complete: "
    #     "period=%s current_period_id=%s metrics=%d",
    #     period,
    #     current_period_id,
    #     len(metrics),
    # )


# ---------------------------------------------------------------------------
# Temporal model update orchestration
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class UpdateTemporalModelService:
    repo_mediator: RepoMediator
    app_state_repo: AppStateRepo
    timebox_temporal_normalisation: TimeboxTemporalNormalisation
    session_temporal_normalisation: SessionTemporalNormalisation
    populate_period_records: PopulatePeriodRecords

    def execute(self):
        # logger.info("Updating temporal model")

        self.populate_period_records.execute()
        self.timebox_temporal_normalisation.execute()
        self.session_temporal_normalisation.execute()

        for period in (
            "day",
            "week",
            "month",
            "quarter",
            "year",
        ):
            calculate_period_metrics(
                period=period,
                app_state_repo=self.app_state_repo,
                repo_mediator=self.repo_mediator,
            )

        # logger.info("Temporal model update complete")


# from dataclasses import dataclass
#
# from kworcs.domain.stateless_services.temporal_normalisation.PopulatePeriodRecords import PopulatePeriodRecords
# from kworcs.domain.stateless_services.temporal_normalisation.SessionTemporalNormalisation import \
#     SessionTemporalNormalisation
# from kworcs.domain.stateless_services.temporal_normalisation.TimeboxTemporalNormalisation import TimeboxTemporalNormalisation
# from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
# from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator
#
# def calculate_period_metrics(period: str, app_state_repo : AppStateRepo, repo_mediator: RepoMediator):
#     current_period_id = app_state_repo.get_current_period_id(period)
#     query = f"""
# INSERT INTO task_duration_metrics (
#     task_id,
#     period_type,
#     period_id,
#     current_duration_ms,
#     current_absence_ms,
#     duration_ms,
#     absence_ms
# )
# SELECT
#     dbtb.task_id,
#     '{period}',
#     dbtb.{period}_id,
#
#     CASE
#         WHEN dbtb.{period}_id = :current_{period}_id
#         THEN SUM(dbtb.duration_ms)
#         ELSE NULL
#     END,
#
#     CASE
#         WHEN dbtb.{period}_id = :current_{period}_id
#         THEN SUM(dbtb.absence_ms)
#         ELSE NULL
#     END,
#
#     CASE
#         WHEN dbtb.{period}_id != :current_{period}_id
#         THEN SUM(dbtb.duration_ms)
#         ELSE NULL
#     END,
#
#     CASE
#         WHEN dbtb.{period}_id != :current_{period}_id
#         THEN SUM(dbtb.absence_ms)
#         ELSE NULL
#     END
#
# FROM day_bounded_timeboxes dbtb
# JOIN periods d
#     ON d.id = dbtb.{period}_id
#
# GROUP BY
#     dbtb.task_id,
#     dbtb.{period}_id
#
# ON CONFLICT(task_id, period_type, period_id)
# DO UPDATE SET
#
#     -- always refresh partial
#     current_duration_ms =
#         excluded.current_duration_ms,
#
#     current_absence_ms =
#         excluded.current_absence_ms,
#
#     -- only seal once
#     duration_ms =
#         COALESCE(
#             task_duration_metrics.duration_ms,
#             excluded.duration_ms
#         ),
#
#     absence_ms =
#         COALESCE(
#             task_duration_metrics.absence_ms,
#             excluded.absence_ms
#         );
# """
#     repo_mediator.db_connection.connection.execute(query, {f"current_{period}_id": current_period_id})
#
# @dataclass(frozen=True)
# class UpdateTemporalModelService:
#     repo_mediator: RepoMediator
#     app_state_repo : AppStateRepo
#     timebox_temporal_normalisation: TimeboxTemporalNormalisation
#     session_temporal_normalisation: SessionTemporalNormalisation
#     populate_period_records: PopulatePeriodRecords
#
#     def execute(self):
#         self.populate_period_records.execute()
#         self.timebox_temporal_normalisation.execute()
#         self.session_temporal_normalisation.execute()
#
#         calculate_period_metrics("day", self.app_state_repo, self.repo_mediator)
#         calculate_period_metrics("week", self.app_state_repo, self.repo_mediator)
#         calculate_period_metrics("month", self.app_state_repo, self.repo_mediator)
#         calculate_period_metrics("quarter", self.app_state_repo, self.repo_mediator)
#         calculate_period_metrics("year", self.app_state_repo, self.repo_mediator)
