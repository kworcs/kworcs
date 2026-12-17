import logging
from dataclasses import dataclass
from datetime import datetime, date
from typing import Mapping, Any, Optional, List, ClassVar

from kworcs.application.Logging.KLogger import KLogger
from kworcs.application.Logging.LogCategories import LogCategory
from kworcs.domain.stateful_services.PeriodManager import PeriodManager
from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.Repository import Repository
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodDto, PeriodRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeboxRepo import DayBoundedTimeboxDto
from kworcs.infrastructure.database.dto.periods import DailyTaskSeriesDto, DailyStackedSeriesDto, TaskSeriesDto, \
    DurationSeriesItemDto, TotalDurationSeriesDto
from collections import defaultdict

from kworcs.ui.ReportsTab.TaskDurationDto import TaskDurationDto


@dataclass()
class MetricsDto:
    id: Optional[int]
    period_type: str
    period_id: int
    task_id: Optional[int]
    duration_ms: int
    absence_ms: int
    current_duration_ms: int
    current_absence_ms: int

    def __init__(self, period_type,
        period_id,
        task_id,
        duration_ms: int,
        absence_ms: int,
        current_duration_ms: int,
        current_absence_ms: int,
        id=None
    ):
        self.period_type = period_type
        self.period_id = period_id
        self.task_id = task_id
        self.id = id
        self.duration_ms = duration_ms
        self.absence_ms = absence_ms
        self.current_duration_ms = current_duration_ms
        self.current_absence_ms = current_absence_ms

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "MetricsDto":
        return cls(
            id=int(row["id"]),
            task_id=int(row["task_id"]),
            period_type=row["period_type"],
            period_id=row["period_id"],
            duration_ms=int(row["duration_ms"]),
            absence_ms=int(row["absence_ms"]),
            current_duration_ms=int(row["current_duration_ms"]) if row["current_duration_ms"] else None,
            current_absence_ms=int(row["current_absence_ms"]) if row["current_absence_ms"] else None,
        )

@dataclass(frozen=True)
class TaskDurationDistributionItemDto:
    task_id: int
    task_name: str
    duration_ms: int

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "TaskDurationDistributionItemDto":
        return cls(
            task_id=int(row["id"]),
            task_name=row["name"],
            duration_ms=row["duration_ms"]
        )
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.DbConnection import DbConnection

@dataclass#(frozen=True)
class MetricsRepo(Repository):
    db_connection: DbConnection
    clock: Clock
    table_name: ClassVar[str] = "task_duration_metrics"
    domain_repo : DomainRepo

    def __post_init__(self):
        self.logger = KLogger(
            logging.getLogger(__name__)
        )

    def get_task_duration_distribution(
            self,
            period_type: str,
            period_id : int,
            domain_id: int
    ):

        rows = self.db_connection.connection.execute(
            f"""
            SELECT
                t.id,
                t.name,
                SUM(COALESCE(m.current_duration_ms, m.duration_ms, 0)) AS duration_ms
            FROM task_duration_metrics m
            JOIN tasks t
                ON t.id = m.task_id
            WHERE m.period_type = ? AND m.period_id = ? AND t.projection_id = ?
            GROUP BY t.id, t.name
            ORDER BY duration_ms DESC
            """,
            (period_type, period_id, domain_id)
        ).fetchall()

        result = [TaskDurationDistributionItemDto(
            task_id=int(row["id"]),
            task_name=row["name"],
            duration_ms=(row["duration_ms"] or 0)
        ) for row in rows]
        return result

    def get_duration_series(
            self,
            period_type: str,
            period_id: int,
            granularity: str,
            domain_id : int
    ):
        filter_column = {
            "week": "week_id",
            "month": "month_id",
            "quarter": "quarter_id",
            "year": "year_id",
        } [period_type]

        granularity_sql = {
            "day": {
                "label": "printf( '%04d-%02d-%02d', p.year, p.month, p.day)",
                "group_by": "p.year, p.month, p.day",
                "order_by": "p.year, p.month, p.day",
            },
            "week": {
                "label": "printf( '%04d-W%02d', p.year, p.week )",
                "group_by": "p.year, p.week",
                "order_by": "p.year, p.week",
            },
            "month": {
                "label": "printf( '%04d-%02d', p.year, p.month )",
                "group_by": "p.year, p.month",
                "order_by": "p.year, p.month",
            },
            "quarter": {
                "label": "printf('%04d-Q%d', p.year, p.quarter)",
                "group_by": "p.year, p.quarter",
                "order_by": "p.year, p.quarter",
            },
            "year": {
                "label": "printf( '%04d', p.year )",
                "group_by": "p.year",
                "order_by": "p.year",
            },
        }[granularity]

        # rows = self.db_connection.connection.execute(f"""
        #     SELECT {granularity_sql["label"]} AS label, t.id AS task_id, t.name AS task_name,
        #         SUM( COALESCE(m.duration_ms, 0) + COALESCE(m.current_duration_ms, 0) ) AS duration_ms
        #     FROM task_duration_metrics m
        #     JOIN periods p ON p.id = m.period_id
        #     JOIN tasks t ON t.id = m.task_id
        #     WHERE m.period_type = 'day' AND p.{filter_column} = ?
        #     GROUP BY  {granularity_sql["group_by"]}, t.id
        #     ORDER BY {granularity_sql["order_by"]}, t.name
        # """, (period_id,)).fetchall()

        # self.logger.debug(
        #     LogCategory.ALGORITHM,
        #     "get_duration_series query: %s", query
        # )

        rows = self.db_connection.connection.execute(f"""
                    SELECT {granularity_sql["label"]} AS label, t.id AS task_id, t.name AS task_name,
                        SUM( COALESCE(m.current_duration_ms, m.duration_ms, 0) ) AS duration_ms
                    FROM task_duration_metrics m
                    JOIN periods p ON p.id = m.period_id
                    JOIN tasks t ON t.id = m.task_id
                    WHERE m.period_type = 'day' AND p.{filter_column} = ? AND t.projection_id = ?
                    GROUP BY  {granularity_sql["group_by"]}, t.id
                    ORDER BY {granularity_sql["order_by"]}, t.name
                """, (period_id, domain_id)).fetchall()

        # self.logger.debug(
        #     "METRICS (get_duration_series) RESULT:",
        #     f"domain_id: {domain_id}",
        #     f"domain_name: {self.domain_repo.get_domain_name(domain_id)}",
        #     f"period_type: {period_type}",
        #     f"period_id: {period_id}",
        #     f"granularity: {granularity}",
        #     [
        #         (r["label"], r["duration_ms"])
        #         for r in rows
        #     ]
        # )

        # self.logger.debug(
        #     "METRICS (get_duration_series) RESULT: "
        #     "domain_id=%s, domain_name=%s, period_type=%s, "
        #     "period_id=%s, granularity=%s, result=%s",
        #     domain_id,
        #     self.domain_repo.get_domain_name(domain_id),
        #     period_type,
        #     period_id,
        #     granularity,
        #     [(r["label"], r["duration_ms"]) for r in rows],
        # )

        self.logger.debug(
            LogCategory.ALGORITHM,
            "get_duration_series: "
            "\n\tdomain(id=%s, name=%s), "
            "\n\tperiod_type=%s, period_id=%s, granularity=%s, "
            "\n\tresult_count=%s\n",
            domain_id, self.domain_repo.get_domain_name(domain_id),
            period_type, period_id, granularity,
            len(rows),
        )

        labels = []
        task_names = {}
        series = defaultdict(lambda: defaultdict(float))

        for r in rows:
            label = r["label"]
            if label not in labels: labels.append(label)
            task_id = r["task_id"]
            task_names[task_id] = r["task_name"]
            series[task_id][label] = ( (r["duration_ms"] or 0) / 3600000 )
        task_series = {
            task_id: [
                series[task_id].get(label, 0.0)
                for label in labels
            ]
            for task_id in series
        }


        return TaskSeriesDto(
            labels=labels,
            task_series=task_series,
            task_names=task_names,
        )

    def add_record(self, metric : MetricsDto) -> int:
        cursor = self.db_connection.connection.execute(
            f"INSERT INTO {self.table_name} (period_type, period_start_utc, task_id, duration_ms, absence_ms)"
            "VALUES (?, ?, ?, ?, ?)",
            (metric.period_type, metric.period_start_utc, metric.task_id,
            metric.duration_ms, metric.absence_ms)
        )
        metric.id = cursor.lastrowid
        return cursor.lastrowid

    def list_all(self) -> List[MetricsDto]:
        rows = self.db_connection.connection.execute( f"SELECT * FROM {self.table_name}", ).fetchall()
        result = [MetricsDto.from_row(r) for r in rows]
        if len(result) == 1: return result[0]
        else: return result

    def create_or_get_metric_record_dto(self, dbtb: DayBoundedTimeboxDto, period_type, day_bounded_dates_repo : PeriodRepo):
        period_start_utc = self.get_period_start_date(dbtb.started_at_ms, period_type)

        # create a DateDto and persist, if this period_start date not yet in dates table
        utc_time = ZonedTime(period_start_utc)
        date_dto = PeriodDto.from_epoch_ms(utc_time.epoch_ms)
        day_bounded_dates_repo.add_dto(date_dto)

        task_id = dbtb.task_id

        rows = self.db_connection.connection.execute(
            f"""
               SELECT *
               FROM {self.table_name}
               WHERE period_type IS ? 
               AND period_start_utc IS ? 
               AND task_id IS ? 
               """, (period_type, period_start_utc, task_id)
        ).fetchall()

        if len(rows) == 0:
            # create a default initialised record, and return the DTO
            dto = MetricsDto(
                period_type=period_type,
                period_start_utc=period_start_utc,
                task_id=dbtb.task_id,
                duration_ms=0,
                absence_ms=0,
            )
            dto.id = self.add_record(dto)
            return dto

        else:
            result = [MetricsDto.from_row(r) for r in rows]
            if len(result) == 1: return result[0]
            else: return result

    def append(self, metrics : List[MetricsDto]):
        for metric in metrics: self.add_record(metric)

    def get_period_start_date(
            self,
            started_at_ms: datetime,
            period_type: str,
    ) -> date:
        return PeriodManager.get_period_start_date(started_at_ms, period_type)

    def persist_updated_metric_value(self, metric_record_dto):
        self.db_connection.connection.execute(
            f"UPDATE {self.table_name} SET duration_ms=?, absence_ms=? WHERE id=?",
            (metric_record_dto.duration_ms, metric_record_dto.absence_ms, metric_record_dto.id)
        )

    def get_task_vector(self, period_type: str, dt: datetime):
        vector_rows = self.db_connection.connection.execute(
            f"""
            SELECT m.*
            FROM task_duration_metrics m
            JOIN periods p ON p.id = m.period_id
            WHERE m.period_type = ? AND p.year = ? AND p.month = ? AND p.day = ?
            ORDER BY m.task_id
            """,
            (period_type, dt.year, dt.month, dt.day)
        ).fetchall()
        if not vector_rows: return None
        return [
            MetricsDto.from_row(r).duration_ms
            for r in vector_rows
        ]

    def get_total_duration_series(
            self,
            period_type: str,
            period_id: int,
            granularity: str
    ) -> TotalDurationSeriesDto:

        filter_column = {
            "day": "day_id",
            "week": "week_id",
            "month": "month_id",
            "quarter": "quarter_id",
            "year": "year_id"
        }[period_type]

        granularity_sql = {
            "day": {
                "period_id": "p.id",
                "label": "printf('%04d-%02d-%02d', p.year, p.month, p.day)",
                "group_by": "p.id, p.year, p.month, p.day",
                "order_by": "p.year, p.month, p.day"
            },
            "week": {
                "period_id": "p.week_id",
                "label": "printf('%04d-W%02d', p.year, p.week)",
                "group_by": "p.week_id, p.year, p.week",
                "order_by": "p.year, p.week"
            },
            "month": {
                "period_id": "p.month_id",
                "label": "printf('%04d-%02d', p.year, p.month)",
                "group_by": "p.month_id, p.year, p.month",
                "order_by": "p.year, p.month"
            },
            "quarter": {
                "period_id": "p.quarter_id",
                "label": "printf('%04d-Q%d', p.year, p.quarter)",
                "group_by": "p.quarter_id, p.year, p.quarter",
                "order_by": "p.year, p.quarter"
            },
            "year": {
                "period_id": "p.year_id",
                "label": "printf('%04d', p.year)",
                "group_by": "p.year_id, p.year",
                "order_by": "p.year"
            }
        }[granularity]

        rows = self.db_connection.connection.execute(f"""
            SELECT
                {granularity_sql["period_id"]} AS period_id,
                {granularity_sql["label"]} AS label,
                SUM(
                    COALESCE(m.current_duration_ms, m.duration_ms, 0)
                ) AS duration_ms
            FROM task_duration_metrics m
            JOIN periods p ON p.id = m.period_id
            WHERE m.period_type = 'day'
              AND p.{filter_column} = ?
            GROUP BY {granularity_sql["group_by"]}
            ORDER BY {granularity_sql["order_by"]}
        """, (period_id,)).fetchall()

        self.logger.debug(
            LogCategory.ALGORITHM,
            "get_total_duration_series: "
            "period_type=%s, period_id=%s, granularity=%s, "
            "result_count=%s\n",
            period_type,
            period_id,
            granularity,
            len(rows),
        )

        return TotalDurationSeriesDto(
            items=[
                DurationSeriesItemDto(
                    period_id=row["period_id"],
                    label=row["label"],
                    duration_hours=(row["duration_ms"] or 0) / 3600000
                )
                for row in rows
            ]
        )

    # def get_total_duration_series(
    #         self,
    #         period_type: str,
    #         period_id: int,
    #         granularity: str
    # ) -> DurationSeriesItemDto:
    #
    #     filter_column = {
    #         "day": "day_id",
    #         "week": "week_id",
    #         "month": "month_id",
    #         "quarter": "quarter_id",
    #         "year": "year_id"
    #     }[period_type]
    #
    #     granularity_sql = {
    #         "day": {
    #             "label": "printf( '%04d-%02d-%02d', p.year, p.month, p.day )",
    #             "group_by": "p.year, p.month, p.day",
    #             "order_by": "p.year, p.month, p.day"
    #         },
    #
    #         "week": {
    #             "label": "printf( '%04d-W%02d', p.year, p.week )",
    #             "group_by": "p.year, p.week",
    #             "order_by": "p.year, p.week"
    #         },
    #
    #         "month": {
    #             "label": "printf( '%04d-%02d', p.year, p.month )",
    #             "group_by": "p.year, p.month",
    #             "order_by": "p.year, p.month"
    #         },
    #
    #         "year": {
    #             "label": "printf('%04d', p.year)",
    #             "group_by": "p.year",
    #             "order_by": "p.year"
    #         }
    #
    #     }[granularity]
    #
    #     rows = self.db_connection.connection.execute(f"""
    #         SELECT {granularity_sql["label"]} AS label,
    #             SUM( COALESCE(m.current_duration_ms, m.duration_ms, 0) ) AS duration_ms
    #         FROM task_duration_metrics m
    #         JOIN periods p ON p.id = m.period_id
    #         WHERE m.period_type='day' AND p.{filter_column}=?
    #         GROUP BY {granularity_sql["group_by"]}
    #         ORDER BY {granularity_sql["order_by"]}
    #     """, (period_id,)).fetchall()
    #
    #     labels = []
    #     values = []
    #
    #     for row in rows:
    #         labels.append( row["label"] )
    #         values.append( (row["duration_ms"] or 0) / 3600000 )
    #
    #     return DurationSeriesItemDto(
    #         labels=labels,
    #         values=values
    #     )

    def get_daily_duration_series(
            self,
            period_type: str,
            period_id: int
    ):
        filter_column = {
            "week": "week_id",
            "month": "month_id",
            "quarter": "quarter_id",
            "year": "year_id"
        }[period_type]

        rows = self.db_connection.connection.execute(f"""
            SELECT p.id AS day_id, p.year, p.month, p.day, t.id AS task_id, t.name AS task_name,
                SUM( COALESCE(m.current_duration_ms, m.duration_ms, 0) ) AS duration_ms
            FROM task_duration_metrics m
            JOIN periods p ON p.id = m.period_id
            JOIN tasks t ON t.id = m.task_id
            WHERE m.period_type = 'day' AND p.{filter_column} = ?
            GROUP BY p.id, t.id
            ORDER BY p.year, p.month, p.day
        """, (period_id,)).fetchall()

        # -----------------------------
        # Build ordered day axis
        # -----------------------------
        days = []
        task_names = {}
        series = defaultdict(lambda: defaultdict(float))

        for r in rows:
            day = f"{r['year']:04d}-{r['month']:02d}-{r['day']:02d}"
            if day not in days: days.append(day)
            task_id = r["task_id"]
            task_names[task_id] = r["task_name"]
            hours = (r["duration_ms"] or 0) / 3600000
            series[task_id][day] = hours

        # -----------------------------
        # Normalize missing values
        # -----------------------------
        task_series = {
            task_id: [
                series[task_id].get(day, 0.0)
                for day in days
            ]
            for task_id in series
        }

        return DailyTaskSeriesDto(
            days=days,
            task_series=task_series,
            task_names=task_names
        )

    @dataclass(frozen=True)
    class DailyStackedSeriesDto:
        days: list[str]
        task_series: dict[int, list[float]]
        task_names: dict[int, str]

    def get_daily_duration_series_for_stacked_bar_chart(self, period_type: str, period_id: int):
        filter_column = {
            "week": "week_id",
            "month": "month_id",
            "quarter": "quarter_id",
            "year": "year_id"
        }[period_type]

        rows = self.db_connection.connection.execute(f"""
            SELECT p.year, p.month, p.day, t.id AS task_id, t.name AS task_name,
                SUM( COALESCE(m.current_duration_ms, m.duration_ms, 0) ) AS duration_ms
            FROM task_duration_metrics m
            JOIN periods p ON p.id = m.period_id
            JOIN tasks t ON t.id = m.task_id
            WHERE m.period_type = 'day' AND p.{filter_column} = ?
            GROUP BY p.id, t.id
            ORDER BY p.year, p.month, p.day
        """, (period_id,)).fetchall()

        days = []
        task_names = {}
        series = defaultdict(lambda: defaultdict(float))

        for r in rows:
            day = f"{r['year']:04d}-{r['month']:02d}-{r['day']:02d}"
            if day not in days: days.append(day)
            task_id = r["task_id"]
            task_names[task_id] = r["task_name"]
            hours = (r["duration_ms"] or 0) / 3600000
            series[task_id][day] = hours
        task_series = {
            task_id: [series[task_id].get(day, 0.0) for day in days]
            for task_id in series
        }
        return DailyStackedSeriesDto(
            days=days,
            task_series=task_series,
            task_names=task_names
        )

    def delete_all(self) -> None:
        self.db_connection.cursor.execute("DELETE FROM task_duration_metrics")

    # def get_task_ids_where_day_id(self, day_period_id):
    #     rows = self.db_connection.cursor.execute(
    #         f"""
    #             SELECT task_id, duration FROM {self.table_name}
    #             WHERE period_type = 'day' AND period_id = ?
    #         """, (day_period_id,)
    #     ).fetchall()
    #     if rows is None: return None
    #     return [ row["task_id"] for row in rows ]

    def get_task_durations_where_day_id(self, day_period_id):
        rows = self.db_connection.cursor.execute(
            f"""
                SELECT
                    t.id AS task_id,
                    t.name AS task_name,
                    COALESCE(
                        m.current_duration_ms,
                        m.duration_ms,
                        0
                    ) AS duration_ms
                FROM {self.table_name} m
                JOIN tasks t ON t.id = m.task_id
                WHERE m.period_type = 'day'
                  AND m.period_id = ?
            """,
            (day_period_id,)
        ).fetchall()

        # return [
        #     (row["task_id"], row["task_name"], row["duration"])
        #     for row in rows
        # ]

        return [
            TaskDurationDto(
                task_id=row["task_id"],
                task_name=row["task_name"],
                duration_ms=row["duration_ms"],
            )
            for row in rows
        ]