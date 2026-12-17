from dataclasses import dataclass

from kworcs.infrastructure.database.validation_mixin.DtoMixin import DtoMixin


@dataclass()
class TimeEntryDto(DtoMixin):
    started_at_ms: int
    timebox_id: int
    duration_seconds: int | None = None
    id: int | None = None
    task_id: int | None = None
    ended_at_ms: int | None = None
    last_pulse_ms: int | None = None
    marked_for_deletion: int | None = None
    timezone_id : int | None = None

    def __post_init__(self):
        self.validate_int_fields(
            "started_at_ms", "ended_at_ms", "duration_seconds",
            "timebox_id", "id", "task_id", "last_pulse_ms", "marked_for_deletion"
        )
        if self.duration_seconds is None:
            self.duration_seconds = 0

    @classmethod
    def from_row(cls, row) -> "TimeEntryDto":
        return cls(
            id                  = cls._required_int(row, "id"),
            started_at_ms       = cls._required_int(row, "started_at_ms"),
            ended_at_ms         = cls._optional_int(row, "ended_at_ms"),
            duration_seconds    = cls._optional_int(row, "duration_seconds"),
            task_id             = cls._required_int(row, "task_id"),
            timebox_id          = cls._required_int(row, "timebox_id"),
            timezone_id         = cls._optional_int(row, "timezone_id"),
            last_pulse_ms       = cls._optional_int(row, "last_pulse_ms"),
            marked_for_deletion = cls._optional_int(row, "marked_for_deletion"),

        )

    def calculate_duration(self):
        if self.ended_at_ms is None or self.started_at_ms is None:
            self.duration_seconds = 0
        else:
            self.duration_seconds = (self.ended_at_ms - self.started_at_ms) / 1000
        return self.duration_seconds