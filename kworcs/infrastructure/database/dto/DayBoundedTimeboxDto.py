from dataclasses import dataclass
from zoneinfo import ZoneInfo

from kworcs.infrastructure.database.dto.TimeboxDto import TimeboxDto
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo
from kworcs.infrastructure.database.validation_mixin.DtoMixin import DtoMixin

@dataclass()
class DayBoundedTimeboxDto(DtoMixin):
    task_id: int
    day_id: int
    week_id: int
    month_id: int
    quarter_id: int
    year_id: int
    orig_timebox_id: int
    started_at_ms: int
    ended_at_ms : int
    #time_zone: str | None = None
    timezone_id : int
    absence_ms : int | None = None
    duration_ms: int | None = None
    id: int | None = None
    #timebox_id: int | None = None

    def __post_init__(self):
        self.validate_int_fields(
            "id", "task_id", "day_id", "week_id", "month_id", "quarter_id", "year_id", "orig_timebox_id",
            "started_at_ms", "ended_at_ms", "duration_ms", "absence_ms",
        )
        if self.absence_ms is None:
            self.absence_ms = 0
        if self.duration_ms is None:
            self.duration_ms = 0

    @classmethod
    def from_row(cls, row) -> "DayBoundedTimeboxDto":
        return cls(
            task_id         = cls._required_int(row, "task_id"),
            orig_timebox_id = cls._required_int(row, "orig_timebox_id"),
            timezone_id     = row["timezone_id"],
            id              = cls._optional_int(row, "id"),
            #timebox_id      = cls._optional_int(row, "timebox_id"),
            started_at_ms   = cls._optional_int(row, "started_at_ms"),
            ended_at_ms     = cls._optional_int(row, "ended_at_ms"),
            #time_zone       = cls._optional_str(row, "time_zone"),
            duration_ms     = cls._optional_int(row, "duration_ms"),
            absence_ms      = cls._optional_int(row, "absence_ms"),
            day_id          = cls._optional_int(row, "day_id"),
            week_id         = cls._optional_int(row, "week_id"),
            month_id        = cls._optional_int(row, "month_id"),
            quarter_id      = cls._optional_int(row, "quarter_id"),
            year_id         = cls._optional_int(row, "year_id"),
        )

    @staticmethod
    def from_timebox(timebox : TimeboxDto, period_repo : PeriodRepo, tb_zoneinfo: ZoneInfo) -> "DayBoundedTimeboxDto":
        # get the period ids
        period_ids = period_repo.get_all_period_ids_for_date(timebox.started_at_ms, tb_zoneinfo)
        return DayBoundedTimeboxDto(
            started_at_ms   = timebox.started_at_ms,
            ended_at_ms     = timebox.ended_at_ms,
            task_id         = timebox.task_id,
            orig_timebox_id = timebox.id,
            timezone_id     = timebox.timezone_id,
            day_id          = period_ids.day_id,
            week_id         = period_ids.week_id,
            month_id        = period_ids.month_id,
            quarter_id      = period_ids.quarter_id,
            year_id         = period_ids.year_id,
        )

    def set_duration(self, duration : int): self.duration_ms = duration



