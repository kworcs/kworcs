from dataclasses import dataclass

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.infrastructure.database.dto.TimeEntryDto import TimeEntryDto
from kworcs.infrastructure.database.validation_mixin.DtoMixin import DtoMixin

@dataclass()
class DayBoundedTimeEntryDto(DtoMixin):
    timebox_id: int
    timezone_id: int
    task_id: int
    started_at_ms: int
    duration_ms: int
    absence_ms : int
    orig_time_entry_id: int
    orig_timebox_id: int
    id: int | None = None
    ended_at_ms: int | None = None

    def __post_init__(self):
        self.validate_int_fields(
            "started_at_ms", "ended_at_ms", "duration_ms",
            "timebox_id", "id", "task_id"
        )
        if self.absence_ms is None:
            self.absence_ms = 0
        if self.duration_ms is None:
            self.duration_ms = 0

    @classmethod
    def from_row(cls, row) -> "DayBoundedTimeEntryDto":
        return cls(
            id                  = cls._optional_int(row, "id"),
            task_id             = cls._required_int(row, "task_id"),
            timebox_id          = cls._required_int(row, "timebox_id"),
            timezone_id         = cls._required_int(row, "timezone_id"),
            started_at_ms       = cls._required_int(row, "started_at_ms"),
            ended_at_ms         = cls._optional_int(row, "ended_at_ms"),
            duration_ms         = cls._optional_int(row, "duration_ms"),
            absence_ms          = cls._optional_int(row, "absence_ms"),
            orig_timebox_id     = cls._optional_int(row, "orig_timebox_id"),
            orig_time_entry_id  = cls._optional_int(row, "orig_time_entry_id"),
        )

    @staticmethod
    def from_time_entry(
            time_entry : TimeEntryDto,
            previous_time_entry_ended_at : int
    ) -> "DayBoundedTimeEntryDto":

        started_at_ms = ZonedTime(time_entry.started_at_ms).epoch_ms
        if time_entry.ended_at_ms:
            ended_at_ms = ZonedTime(time_entry.ended_at_ms).epoch_ms
            duration_ms = ended_at_ms - started_at_ms
        else:
            ended_at_ms = None
            duration_ms = 0
        if previous_time_entry_ended_at:
            absence_ms = started_at_ms - ZonedTime(previous_time_entry_ended_at).epoch_ms
        else:
            absence_ms = 0

        return DayBoundedTimeEntryDto(
            started_at_ms=started_at_ms,
            ended_at_ms=ended_at_ms,
            duration_ms=duration_ms,
            absence_ms=absence_ms,
            task_id=time_entry.task_id,
            timebox_id=None,
            timezone_id=time_entry.timezone_id,
            orig_timebox_id=time_entry.timebox_id,
            orig_time_entry_id = time_entry.id,
        )

    def calculate_duration(self): self.duration_ms = self.ended_at_ms - self.started_at_ms
