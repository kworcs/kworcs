from dataclasses import dataclass
from kworcs.infrastructure.database.validation_mixin.DtoMixin import DtoMixin


@dataclass()
class TimeboxDto(DtoMixin):
    id: int
    started_at_ms: int
    timezone_id: int
    task_id: int | None = None
    ended_at_ms: int | None = None
    duration_ms : int | None = None
    last_pulse_ms: int | None = None
    marked_for_deletion: int | None = None

    def __post_init__(self):
        self.validate_int_fields(
            "started_at_ms", "ended_at_ms", "duration_ms", "id", "task_id", "last_pulse_ms", "marked_for_deletion"
        )
        if self.duration_ms is None:
            self.duration_ms = 0

    @classmethod
    def from_row(cls, row) -> "TimeboxDto":
        return cls(
            id                   = cls._required_int(row, "id"),
            task_id              = cls._optional_int(row, "task_id"),
            started_at_ms        = cls._required_int(row, "started_at_ms"),
            ended_at_ms          = cls._optional_int(row, "ended_at_ms"),
            timezone_id          = cls._optional_str(row, "timezone_id"),
            last_pulse_ms        = cls._optional_int(row, "last_pulse_ms"),
            marked_for_deletion  = cls._optional_int(row, "marked_for_deletion"),
        )

