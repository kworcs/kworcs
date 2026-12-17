from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class PeriodKey:
    period_type: str   # "day" | "week" | "month" | "quarter" | "year"
    period_id: int

@dataclass(frozen=True)
class Period:
    id: int
    period_type: str
    year: int
    month: Optional[int]
    day: Optional[int]
    week: Optional[int]
    quarter: Optional[int]

@dataclass(frozen=True)
class PeriodOption:
    key: PeriodKey
    label: str   # UI-friendly string
    period: Period

@dataclass(frozen=True)
class PeriodOption:
    period_id: int
    label: str

@dataclass(frozen=True)
class AvailablePeriods:
    days: list[PeriodOption]
    weeks: list[PeriodOption]
    months: list[PeriodOption]
    quarters: list[PeriodOption]
    years: list[PeriodOption]

@dataclass(frozen=True)
class TaskSeriesDto:
    labels: list[str]
    task_series: dict[int, list[float]]  # task_id → values per day
    task_names: dict[int, str]

@dataclass(frozen=True)
class DailyTaskSeriesDto:
    days: list[str]
    task_series: dict[int, list[float]]  # task_id → values per day
    task_names: dict[int, str]

@dataclass(frozen=True)
class DailyStackedSeriesDto:
    days: list[str]
    task_series: dict[int, list[float]]
    task_names: dict[int, str]

# @dataclass
# class DurationSeriesItemDto:
#     #period_ids: list[str]
#     labels: list[str]
#     values: list[float]

@dataclass(frozen=True)
class DurationSeriesItemDto:
    period_id: int
    label: str
    duration_hours: float

@dataclass(frozen=True)
class TotalDurationSeriesDto:
    items: list[DurationSeriesItemDto]