from typing import List, ClassVar

from kworcs.infrastructure.database.dto.DayBoundedTimeEntryDto import DayBoundedTimeEntryDto
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo

from dataclasses import dataclass
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.DbConnection import DbConnection


@dataclass#(frozen=True)
class DayBoundedTimeEntryRepo(TimeEntryRepo):
    db_connection: DbConnection
    clock: Clock
    table_name: ClassVar[str] = "day_bounded_time_entries"

    def get_by_timebox_id(self, timebox_id) -> List[DayBoundedTimeEntryDto]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE timebox_id=?", (timebox_id,)
        ).fetchall()
        return [
            DayBoundedTimeEntryDto.from_row(row)
            for row in rows
        ]

    def add_record(self, day_bound_time_entry : DayBoundedTimeEntryDto):
        started_at_ms = day_bound_time_entry.started_at_ms
        ended_at_ms = day_bound_time_entry.ended_at_ms
        duration_ms = day_bound_time_entry.duration_ms
        absence_ms = day_bound_time_entry.absence_ms
        task_id = day_bound_time_entry.task_id
        timebox_id = day_bound_time_entry.timebox_id
        timezone_id = day_bound_time_entry.timezone_id
        orig_time_entry_id = day_bound_time_entry.orig_time_entry_id
        orig_timebox_id = day_bound_time_entry.orig_timebox_id
        cursor = self.db_connection.connection.execute(
            f"INSERT INTO {self.table_name} (started_at_ms, ended_at_ms, duration_ms, absence_ms, task_id, timebox_id, timezone_id, orig_timebox_id, orig_time_entry_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (started_at_ms, ended_at_ms, duration_ms, absence_ms, task_id, timebox_id, timezone_id, orig_timebox_id, orig_time_entry_id)
        )
        day_bound_time_entry.id = cursor.lastrowid

    def append(self, day_bound_time_entries : List[DayBoundedTimeEntryDto]):
        for day_bound_time_entry in day_bound_time_entries:
            self.add_record(day_bound_time_entry)

    def get_timebox_id(self, id):
        return self.get_int_where_id("timebox_id", id)

    def save_durations(self, dbte : DayBoundedTimeEntryDto):
        cur = self.db_connection.connection.execute(
            f"""
            UPDATE {self.table_name}
            SET duration_ms=?, absence_ms=?
            WHERE id=?
            """,
            (dbte.duration_ms, dbte.absence_ms, dbte.id)
        )

    def get_by_id(self, time_entry_id) -> DayBoundedTimeEntryDto:
        row = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE id=?", (time_entry_id,)
        ).fetchone()
        return DayBoundedTimeEntryDto.from_row(row)

    def delete_all(self) -> None:
        self.db_connection.cursor.execute("DELETE FROM day_bounded_time_entries")

    def get_dto_vector(self) -> list[DayBoundedTimeEntryDto]:
        rows = self.get_row_vector()
        return [DayBoundedTimeEntryDto.from_row(row) for row in rows]